#!/usr/bin/env python3
"""Standalone prototype of the manual-corners prefill logic, iter21.

Pure logic only. No repo imports, no repo tooling, no UI. This mirrors
the proposed app-side state machine in spec-prefill-iter21.md so the
safety invariants can be checked standalone:

- Auto corners only PREFILL manual corner handle positions.
- User confirmation is always required. There is no auto-accept path:
  no transition reaches a board read or review without an explicit
  confirm event, and no transition accepts a read without review.
- Catastrophic detector quads are declined to a neutral manual
  default quad, never prefilled. Borderline quads take the warn
  route, which blocks confirm until every corner is dragged or
  explicitly confirmed one by one.
- Moving a corner after a read discards the read.
- Decline routing is preserved: a declined read still goes to
  mandatory Board/Photo review, and even a non-declined read does.

Coordinates are normalized image coordinates, x and y in [0, 1],
corners ordered top-left, top-right, bottom-right, bottom-left.
Thresholds below are proposal values for the spec, not measured
product constants; they need on-device and honest-set validation
before landing. No numeric confidence is exposed to any UI layer:
route and plain-language reasons only.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from enum import Enum


class Route(Enum):
    ACCEPT_PREFILL = "accept_prefill"      # prefill, confirm still required
    WARN_PREFILL = "warn_prefill"          # prefill, per-corner engagement required
    MANUAL_DEFAULT = "manual_default"      # neutral inset quad, no detector prefill


class Stage(Enum):
    CORNERS = "corners"
    REVIEW = "review"                      # mandatory Board/Photo review
    DONE = "done"                          # only via explicit review confirmation


# Proposal gate thresholds (normalized coordinates). Unvalidated.
AREA_MIN = 0.08          # below: catastrophic, decline to manual default
AREA_MAX = 0.98          # above: catastrophic (quad swallows whole frame)
AREA_WARN_MIN = 0.15     # below: warn
AREA_WARN_MAX = 0.92     # above: warn (possible tray swallow, GiYJ kind)
EDGE_MIN = 0.05          # shortest edge below: catastrophic
EDGE_RATIO_MAX = 6.0     # longest/shortest edge above: catastrophic
EDGE_RATIO_WARN = 3.5    # above: warn
ASPECT_WARN = 2.2        # mean horizontal / mean vertical outside 1/2.2..2.2: warn
CORNER_MARGIN = 0.0      # corners must be inside the image
ANGLE_MIN_DEG = 25.0     # interior angle below: catastrophic (degenerate spike)
ANGLE_WARN_DEG = 45.0    # below: warn

MANUAL_DEFAULT_QUAD = ((0.08, 0.08), (0.92, 0.08), (0.92, 0.92), (0.08, 0.92))

# Flag cuts by confirmed-quad provenance (iter19 proposal, development-set
# derived). Proposal to verify, not a measured result.
FLAG_CUTS = {
    "auto": {"priority": 0.50, "needs_check": 0.81, "bar": 0.35},
    "manual": {"priority": 0.53, "needs_check": 0.79, "bar": 0.38},
}

Point = tuple[float, float]
Quad = tuple[Point, Point, Point, Point]


def _cross(o: Point, a: Point, b: Point) -> float:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def _dist(a: Point, b: Point) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def quad_area(quad: Quad) -> float:
    s = 0.0
    for i in range(4):
        x1, y1 = quad[i]
        x2, y2 = quad[(i + 1) % 4]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2.0


def is_convex(quad: Quad) -> bool:
    signs = []
    for i in range(4):
        c = _cross(quad[i], quad[(i + 1) % 4], quad[(i + 2) % 4])
        if abs(c) < 1e-12:
            return False
        signs.append(c > 0)
    return all(signs) or not any(signs)


def interior_angles_deg(quad: Quad) -> list[float]:
    angles = []
    for i in range(4):
        prev_p, p, next_p = quad[i - 1], quad[i], quad[(i + 1) % 4]
        v1 = (prev_p[0] - p[0], prev_p[1] - p[1])
        v2 = (next_p[0] - p[0], next_p[1] - p[1])
        n1, n2 = math.hypot(*v1), math.hypot(*v2)
        if n1 == 0 or n2 == 0:
            angles.append(0.0)
            continue
        cosang = max(-1.0, min(1.0, (v1[0] * v2[0] + v1[1] * v2[1]) / (n1 * n2)))
        angles.append(math.degrees(math.acos(cosang)))
    return angles


@dataclass
class GateResult:
    route: Route
    reasons: list[str] = field(default_factory=list)  # internal only, never UI scores


def catastrophic_gate(quad) -> GateResult:
    """Classify a detector quad. Catastrophic geometry declines to
    manual default; borderline geometry warns; clean geometry may
    prefill. This gate never accepts anything by itself."""
    try:
        pts = tuple((float(x), float(y)) for x, y in quad)
    except (TypeError, ValueError):
        return GateResult(Route.MANUAL_DEFAULT, ["unparseable_quad"])
    if len(pts) != 4 or any(not (math.isfinite(x) and math.isfinite(y)) for x, y in pts):
        return GateResult(Route.MANUAL_DEFAULT, ["non_finite_or_wrong_count"])
    if any(x < -CORNER_MARGIN or x > 1 + CORNER_MARGIN or
           y < -CORNER_MARGIN or y > 1 + CORNER_MARGIN for x, y in pts):
        return GateResult(Route.MANUAL_DEFAULT, ["corner_outside_image"])
    if len(set(pts)) < 4:
        return GateResult(Route.MANUAL_DEFAULT, ["duplicate_corner"])
    if not is_convex(pts):
        return GateResult(Route.MANUAL_DEFAULT, ["non_convex_or_self_intersecting"])

    area = quad_area(pts)
    edges = [_dist(pts[i], pts[(i + 1) % 4]) for i in range(4)]
    angles = interior_angles_deg(pts)
    catastrophic = []
    if area < AREA_MIN:
        catastrophic.append("area_too_small")
    if area > AREA_MAX:
        catastrophic.append("area_too_large")
    if min(edges) < EDGE_MIN:
        catastrophic.append("edge_too_short")
    if max(edges) / max(min(edges), 1e-12) > EDGE_RATIO_MAX:
        catastrophic.append("edge_ratio_extreme")
    if min(angles) < ANGLE_MIN_DEG:
        catastrophic.append("angle_degenerate")
    if catastrophic:
        return GateResult(Route.MANUAL_DEFAULT, catastrophic)

    warn = []
    if area < AREA_WARN_MIN:
        warn.append("area_small")
    if area > AREA_WARN_MAX:
        warn.append("area_large_possible_tray_swallow")
    if max(edges) / min(edges) > EDGE_RATIO_WARN:
        warn.append("edge_ratio_high")
    if min(angles) < ANGLE_WARN_DEG:
        warn.append("angle_sharp")
    horiz = (edges[0] + edges[2]) / 2.0
    vert = (edges[1] + edges[3]) / 2.0
    aspect = horiz / max(vert, 1e-12)
    if aspect > ASPECT_WARN or aspect < 1.0 / ASPECT_WARN:
        warn.append("aspect_unusual")
    if warn:
        return GateResult(Route.WARN_PREFILL, warn)
    return GateResult(Route.ACCEPT_PREFILL, [])


def quad_is_confirmable(quad: Quad) -> bool:
    """User-edited quads: confirm is blocked while invalid, with plain
    copy in the UI. Same catastrophic floor as the gate, but a user
    quad is never silently replaced."""
    return catastrophic_gate(quad).route is not Route.MANUAL_DEFAULT


@dataclass
class PrefillSession:
    """Corner stage plus mandatory review. Every path to REVIEW goes
    through confirm_corners(); every path to DONE goes through
    confirm_review(). There is deliberately no other transition."""

    route: Route
    quad: Quad
    stage: Stage = Stage.CORNERS
    dragged: set[int] = field(default_factory=set)
    corner_confirmed: set[int] = field(default_factory=set)
    read_declined: bool | None = None
    read_present: bool = False

    @classmethod
    def start(cls, detector_quad=None, detector_available: bool = True,
              forced_manual: bool = False) -> "PrefillSession":
        """forced_manual covers landscape, diagonal, and end-on routes
        where detector behavior is rejected (iter14 to iter17)."""
        if forced_manual or not detector_available or detector_quad is None:
            return cls(Route.MANUAL_DEFAULT, MANUAL_DEFAULT_QUAD)
        gate = catastrophic_gate(detector_quad)
        if gate.route is Route.MANUAL_DEFAULT:
            return cls(Route.MANUAL_DEFAULT, MANUAL_DEFAULT_QUAD)
        quad = tuple((float(x), float(y)) for x, y in detector_quad)
        return cls(gate.route, quad)  # type: ignore[arg-type]

    @property
    def provenance(self) -> str:
        """Flag-cut provenance: untouched accept prefill is auto;
        anything dragged, warned, or manual is manual (iter19)."""
        if self.route is Route.ACCEPT_PREFILL and not self.dragged:
            return "auto"
        return "manual"

    def flag_cuts(self) -> dict:
        return FLAG_CUTS[self.provenance]

    def drag_corner(self, index: int, point: Point) -> None:
        if self.stage is Stage.DONE:
            raise RuntimeError("session done")
        quad = list(self.quad)
        quad[index] = (float(point[0]), float(point[1]))
        self.quad = tuple(quad)  # type: ignore[assignment]
        self.dragged.add(index)
        if self.stage is Stage.REVIEW:
            # Corner moved after seeing the read: discard the read,
            # return to corner stage. Stale counts never shown
            # against new corners.
            self.stage = Stage.CORNERS
            self.read_present = False
            self.read_declined = None

    def confirm_corner(self, index: int) -> None:
        if self.stage is not Stage.CORNERS:
            raise RuntimeError("corner confirm only in corner stage")
        self.corner_confirmed.add(index)

    def can_confirm_corners(self) -> bool:
        if self.stage is not Stage.CORNERS:
            return False
        if not quad_is_confirmable(self.quad):
            return False
        if self.route is Route.WARN_PREFILL:
            engaged = self.dragged | self.corner_confirmed
            if engaged != {0, 1, 2, 3}:
                return False
        return True

    def confirm_corners(self, read_declined: bool) -> None:
        """The only transition into review. Runs the read on the
        confirmed quad; decline state does not change routing:
        review is mandatory either way."""
        if not self.can_confirm_corners():
            raise RuntimeError("corners not confirmable")
        self.stage = Stage.REVIEW
        self.read_present = True
        self.read_declined = bool(read_declined)

    def back_to_corners(self) -> None:
        if self.stage is not Stage.REVIEW:
            raise RuntimeError("only from review")
        self.stage = Stage.CORNERS
        self.read_present = False
        self.read_declined = None

    def confirm_review(self) -> None:
        """The only transition to DONE. No read, declined or not,
        is accepted without this explicit user action."""
        if self.stage is not Stage.REVIEW or not self.read_present:
            raise RuntimeError("review confirmation requires a read in review")
        self.stage = Stage.DONE
