#!/usr/bin/env python3
"""Standalone synthetic checks for prefill_logic. No repo tooling.

Run: python3 test_prefill_logic.py
Prints pass counts and exits nonzero on any failure.
"""
from __future__ import annotations

import itertools
import math
import random
import sys

from prefill_logic import (
    MANUAL_DEFAULT_QUAD, PrefillSession, Route, Stage, catastrophic_gate,
    quad_is_confirmable,
)

PASS = 0
FAIL = 0
FAILURES: list[str] = []


def check(name: str, cond: bool) -> None:
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        FAILURES.append(name)


def raises(fn) -> bool:
    try:
        fn()
        return False
    except RuntimeError:
        return True


GOOD = ((0.10, 0.10), (0.90, 0.10), (0.90, 0.90), (0.10, 0.90))
GOOD_TRAP = ((0.15, 0.12), (0.85, 0.08), (0.92, 0.88), (0.08, 0.92))

# --- Gate classification on synthetic corner cases ---
gate_cases = [
    ("good_square_accept", GOOD, Route.ACCEPT_PREFILL),
    ("good_trapezoid_accept", GOOD_TRAP, Route.ACCEPT_PREFILL),
    ("reversed_winding_accept", tuple(reversed(GOOD)), Route.ACCEPT_PREFILL),
    ("tiny_quad_decline", ((0.45, 0.45), (0.55, 0.45), (0.55, 0.55), (0.45, 0.55)),
     Route.MANUAL_DEFAULT),
    ("whole_frame_decline", ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)),
     Route.MANUAL_DEFAULT),
    ("bowtie_decline", ((0.1, 0.1), (0.9, 0.9), (0.9, 0.1), (0.1, 0.9)),
     Route.MANUAL_DEFAULT),
    ("concave_decline", ((0.1, 0.1), (0.9, 0.1), (0.5, 0.45), (0.1, 0.9)),
     Route.MANUAL_DEFAULT),
    ("duplicate_corner_decline", ((0.1, 0.1), (0.9, 0.1), (0.9, 0.1), (0.1, 0.9)),
     Route.MANUAL_DEFAULT),
    ("corner_outside_decline", ((-0.05, 0.1), (0.9, 0.1), (0.9, 0.9), (0.1, 0.9)),
     Route.MANUAL_DEFAULT),
    ("nan_decline", ((math.nan, 0.1), (0.9, 0.1), (0.9, 0.9), (0.1, 0.9)),
     Route.MANUAL_DEFAULT),
    ("inf_decline", ((0.1, 0.1), (math.inf, 0.1), (0.9, 0.9), (0.1, 0.9)),
     Route.MANUAL_DEFAULT),
    ("none_decline", None, Route.MANUAL_DEFAULT),
    ("three_points_decline", ((0.1, 0.1), (0.9, 0.1), (0.9, 0.9)),
     Route.MANUAL_DEFAULT),
    ("sliver_decline", ((0.05, 0.48), (0.95, 0.48), (0.95, 0.53), (0.05, 0.53)),
     Route.MANUAL_DEFAULT),
    ("tray_swallow_wide_warn", ((0.01, 0.02), (0.99, 0.02), (0.99, 0.98), (0.01, 0.98)),
     Route.WARN_PREFILL),
    ("small_board_warn", ((0.30, 0.30), (0.68, 0.30), (0.68, 0.68), (0.30, 0.68)),
     Route.WARN_PREFILL),
    ("concave_spike_decline", ((0.10, 0.10), (0.90, 0.10), (0.90, 0.90), (0.55, 0.55)),
     Route.MANUAL_DEFAULT),
    ("sharp_angle_warn", ((0.05, 0.50), (0.45, 0.35), (0.95, 0.50), (0.45, 0.65)),
     Route.WARN_PREFILL),
]
for name, quad, expected in gate_cases:
    got = catastrophic_gate(quad).route if quad is not None else \
        PrefillSession.start(None).route
    check(f"gate:{name}", got is expected)

# --- Session routing: catastrophic never prefills detector quad ---
s = PrefillSession.start(((0.45, 0.45), (0.55, 0.45), (0.55, 0.55), (0.45, 0.55)))
check("catastrophic_uses_manual_default_quad", s.quad == MANUAL_DEFAULT_QUAD)
check("catastrophic_route_manual", s.route is Route.MANUAL_DEFAULT)
s = PrefillSession.start(GOOD, detector_available=False)
check("detector_unavailable_manual", s.route is Route.MANUAL_DEFAULT
      and s.quad == MANUAL_DEFAULT_QUAD)
s = PrefillSession.start(GOOD, forced_manual=True)
check("forced_manual_diagonal_route", s.route is Route.MANUAL_DEFAULT
      and s.quad == MANUAL_DEFAULT_QUAD)
s = PrefillSession.start(GOOD)
check("accept_prefills_detector_quad", s.route is Route.ACCEPT_PREFILL and s.quad == GOOD)

# --- No auto-accept: review/done unreachable without explicit confirms ---
s = PrefillSession.start(GOOD)
check("starts_in_corners", s.stage is Stage.CORNERS)
check("confirm_review_blocked_before_read", raises(s.confirm_review))
check("back_to_corners_blocked_in_corners", raises(s.back_to_corners))
s.confirm_corners(read_declined=True)
check("declined_read_goes_to_review", s.stage is Stage.REVIEW and s.read_declined)
s.confirm_review()
check("done_only_after_review_confirm", s.stage is Stage.DONE)
check("drag_blocked_when_done", raises(lambda: s.drag_corner(0, (0.2, 0.2))))

s = PrefillSession.start(GOOD)
s.confirm_corners(read_declined=False)
check("non_declined_read_still_review", s.stage is Stage.REVIEW)
check("non_declined_not_done", s.stage is not Stage.DONE)

# --- Warn route blocks confirm until every corner engaged ---
WARN_QUAD = ((0.01, 0.02), (0.99, 0.02), (0.99, 0.98), (0.01, 0.98))
s = PrefillSession.start(WARN_QUAD)
check("warn_route", s.route is Route.WARN_PREFILL)
check("warn_confirm_blocked_initially", not s.can_confirm_corners())
check("warn_confirm_corners_raises", raises(lambda: s.confirm_corners(True)))
for i in range(3):
    s.confirm_corner(i)
check("warn_blocked_at_3_of_4", not s.can_confirm_corners())
s.drag_corner(3, (0.03, 0.96))
check("warn_unblocked_after_all_engaged", s.can_confirm_corners())
s.confirm_corners(read_declined=True)
check("warn_reaches_review_after_confirm", s.stage is Stage.REVIEW)

# --- Invalid user quad blocks confirm, never silently replaced ---
s = PrefillSession.start(GOOD)
s.drag_corner(1, (0.05, 0.95))  # bowtie-ish
check("invalid_user_quad_not_confirmable", not s.can_confirm_corners())
check("invalid_user_quad_kept_not_replaced", s.quad[1] == (0.05, 0.95))
check("confirmable_helper_agrees", not quad_is_confirmable(s.quad))
s.drag_corner(1, (0.88, 0.12))
check("fixed_quad_confirmable", s.can_confirm_corners())

# --- Corner move after read discards read ---
s = PrefillSession.start(GOOD)
s.confirm_corners(read_declined=False)
s.drag_corner(0, (0.12, 0.12))
check("drag_after_read_returns_to_corners", s.stage is Stage.CORNERS)
check("drag_after_read_discards_read", not s.read_present and s.read_declined is None)
check("confirm_review_blocked_after_discard", raises(s.confirm_review))

# --- Back to corners keeps quad, discards read ---
s = PrefillSession.start(GOOD_TRAP)
s.confirm_corners(read_declined=True)
s.back_to_corners()
check("back_keeps_quad", s.quad == GOOD_TRAP)
check("back_discards_read", not s.read_present)

# --- Flag-cut provenance ---
s = PrefillSession.start(GOOD)
check("untouched_accept_auto_cuts", s.provenance == "auto"
      and s.flag_cuts() == {"priority": 0.50, "needs_check": 0.81, "bar": 0.35})
s.drag_corner(0, (0.11, 0.11))
check("dragged_becomes_manual_cuts", s.provenance == "manual"
      and s.flag_cuts() == {"priority": 0.53, "needs_check": 0.79, "bar": 0.38})
s = PrefillSession.start(WARN_QUAD)
check("warn_is_manual_cuts", s.provenance == "manual")
s = PrefillSession.start(None)
check("manual_default_is_manual_cuts", s.provenance == "manual")

# --- Exhaustive-ish invariant sweep: random event sequences never
# reach DONE without both confirms, never reach REVIEW without
# confirm_corners. Deterministic seed. ---
rng = random.Random(20261213)
violations = 0
trials = 4000
for _ in range(trials):
    quad = rng.choice([GOOD, GOOD_TRAP, WARN_QUAD, None,
                       ((0.45, 0.45), (0.55, 0.45), (0.55, 0.55), (0.45, 0.55))])
    s = PrefillSession.start(quad, forced_manual=rng.random() < 0.2)
    confirmed_corners = False
    confirmed_review = False
    for _step in range(12):
        action = rng.choice(["drag", "confirm_corner", "confirm_corners",
                             "confirm_review", "back"])
        try:
            if action == "drag":
                s.drag_corner(rng.randrange(4),
                              (rng.uniform(0.02, 0.98), rng.uniform(0.02, 0.98)))
                confirmed_corners = False  # read discarded if it existed
            elif action == "confirm_corner":
                s.confirm_corner(rng.randrange(4))
            elif action == "confirm_corners":
                s.confirm_corners(read_declined=rng.random() < 0.5)
                confirmed_corners = True
            elif action == "confirm_review":
                s.confirm_review()
                confirmed_review = True
            elif action == "back":
                s.back_to_corners()
                confirmed_corners = False
        except RuntimeError:
            pass
        if s.stage is Stage.REVIEW and not confirmed_corners:
            violations += 1
        if s.stage is Stage.DONE and not (confirmed_corners and confirmed_review):
            violations += 1
check(f"random_event_sweep_no_auto_accept_{trials}_trials", violations == 0)

# --- Gate fuzz: random quads never crash, routes always valid,
# manual-default sessions never carry the detector quad. ---
fuzz_bad = 0
fuzz_trials = 4000
for _ in range(fuzz_trials):
    quad = tuple((rng.uniform(-0.2, 1.2), rng.uniform(-0.2, 1.2)) for _ in range(4))
    gate = catastrophic_gate(quad)
    if gate.route not in (Route.ACCEPT_PREFILL, Route.WARN_PREFILL, Route.MANUAL_DEFAULT):
        fuzz_bad += 1
    sess = PrefillSession.start(quad)
    if gate.route is Route.MANUAL_DEFAULT and sess.quad != MANUAL_DEFAULT_QUAD:
        fuzz_bad += 1
    if sess.route is Route.WARN_PREFILL and sess.can_confirm_corners():
        fuzz_bad += 1
check(f"gate_fuzz_{fuzz_trials}_quads", fuzz_bad == 0)

# --- Permutations of a good quad: exactly the 8 rotation/winding
# orderings are geometrically valid; the other 16 (bowties and
# concave orderings) must decline. Rotation itself is not detectable
# by geometry: corner identity (TL, TR, BR, BL) is the detector
# contract, and mandatory user confirmation is the backstop. ---
perm_routes = [catastrophic_gate(p).route for p in itertools.permutations(GOOD)]
check("permutations_8_geometric_16_decline",
      perm_routes.count(Route.ACCEPT_PREFILL) == 8
      and perm_routes.count(Route.MANUAL_DEFAULT) == 16)

print(f"PASS {PASS} FAIL {FAIL}")
if FAILURES:
    print("failures:", ", ".join(FAILURES))
sys.exit(1 if FAIL else 0)
