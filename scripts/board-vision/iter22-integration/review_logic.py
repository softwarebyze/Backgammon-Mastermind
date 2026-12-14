#!/usr/bin/env python3
"""Standalone review-stage logic prototype, iter22.

Extends the iter21 prefill prototype (prefill_logic.py, copied
unchanged into this directory) with the review-stage edge cases the
iter21 spec left implicit. Pure logic only: no repo imports, no repo
tooling, no UI, nothing compiled or integrated. Mandatory Board/Photo
review is retained; there is no auto-accept path anywhere here.

Rules encoded, with provenance:

- Decline gate (iter16, confirmed, not re-tuned): decline when the
  minimum strip chosen_prob over strips 0 to 25 is below 0.6, or the
  bar margin (top-two gap of the single signed bar observation) is
  below tau 0.55. Tau is an acceptance gate only, never a displayed
  flag and never a substitute for the decline cut (iter16: tau alone
  accepted 4/221 auto boards, all wrong). Declined and non-declined
  reads both land in mandatory review.
- Bar halves are always confirmed by the user (iter16/iter17). Bar
  escalation (qnet cut 0.38 manual, 0.35 auto, development-set
  derived) only orders the review queue; it never gates acceptance
  and never removes the always-confirm bar prompt.
- Totals: each side has 15 checkers across points plus bar plus
  borne off. Borne-off is slack in the reader (iter17) and is not
  copied into the observation; the review confirm names the
  borne-off counts explicitly (iter16 preview), and the final Use
  action stays disabled until totals are valid, the borne-off
  confirm is given, and the on-roll side is chosen.
- Sign ambiguity (the Japan F12tRMaLh6w kind, still sign-ambiguous
  and excluded in the checkpoint): when the sign mapping (which
  checker color is which side) cannot be determined, the read must
  not guess. Review blocks completion until the user explicitly
  confirms the color-to-side assignment; swapping it mirrors every
  signed count. No default assignment is silently applied.
- Undo and correction: every correction in review is undoable and
  redoable; a new correction clears the redo stack; any correction,
  undo, or redo after the borne-off confirm or on-roll choice
  resets both, so a stale confirmation never covers changed counts.
  Nothing is editable after the final confirmation.

No numeric confidence, margin, or score is exposed to any UI layer:
functions return booleans, tiers, and plain reason codes only.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

DECLINE_MIN_CONF = 0.6     # iter16 decline cut, confirmed not re-tuned
BAR_MARGIN_TAU = 0.55      # iter16 tau, acceptance gate only
BAR_ESCALATION_CUT = {"auto": 0.35, "manual": 0.38}  # development-set
CHECKERS_PER_SIDE = 15
POINTS = 24
SIDES = ("white", "black")


def decline_decision(strip_chosen_probs, bar_margin) -> tuple[bool, list[str]]:
    """True means decline. Decline routes to mandatory review, same
    as a non-declined read; it never accepts and never discards.

    Malformed inputs (wrong strip count, non-finite, out of range)
    decline: a broken read is never treated as confident."""
    reasons: list[str] = []
    try:
        probs = [float(p) for p in strip_chosen_probs]
    except (TypeError, ValueError):
        return True, ["malformed_strip_probs"]
    if len(probs) != 26 or any(not math.isfinite(p) or p < 0.0 or p > 1.0
                               for p in probs):
        return True, ["malformed_strip_probs"]
    if min(probs) < DECLINE_MIN_CONF:
        reasons.append("min_strip_conf_below_decline_cut")
    try:
        margin = float(bar_margin)
    except (TypeError, ValueError):
        return True, reasons + ["malformed_bar_margin"]
    if not math.isfinite(margin) or margin < 0.0 or margin > 1.0:
        reasons.append("malformed_bar_margin")
    elif margin < BAR_MARGIN_TAU:
        reasons.append("bar_margin_below_tau")
    return bool(reasons), reasons


def bar_escalated(bar_qnet, provenance: str) -> bool:
    """Queue-ordering signal only. Malformed input escalates (puts
    the bar first in the queue); it can never un-flag the bar,
    because both bar halves are always confirmed regardless."""
    try:
        q = float(bar_qnet)
    except (TypeError, ValueError):
        return True
    if not math.isfinite(q):
        return True
    return q < BAR_ESCALATION_CUT[provenance]


@dataclass
class BoardCounts:
    """Signed counts per point plus bar, per side. points[i] is a
    signed count: positive white, negative black, zero empty. A
    point never holds both colors; that is enforced by construction
    of corrections, and validated here for reader output."""

    points: list[int] = field(default_factory=lambda: [0] * POINTS)
    bar: dict = field(default_factory=lambda: {"white": 0, "black": 0})

    def validate(self) -> list[str]:
        problems = []
        if len(self.points) != POINTS:
            problems.append("wrong_point_count")
        if any(not isinstance(c, int) or isinstance(c, bool)
               for c in self.points):
            problems.append("non_integer_point_count")
        if any(abs(c) > CHECKERS_PER_SIDE for c in self.points
               if isinstance(c, int)):
            problems.append("point_count_over_15")
        for side in SIDES:
            b = self.bar.get(side)
            if not isinstance(b, int) or isinstance(b, bool) or b < 0 \
                    or b > CHECKERS_PER_SIDE:
                problems.append(f"bar_{side}_invalid")
        return problems

    def on_board(self, side: str) -> int:
        if side == "white":
            return sum(c for c in self.points if c > 0) + self.bar["white"]
        return sum(-c for c in self.points if c < 0) + self.bar["black"]

    def borne_off(self, side: str) -> int:
        """Slack: 15 minus on-board. Negative means over-counted,
        which is a totals error the user must fix, never clamped."""
        return CHECKERS_PER_SIDE - self.on_board(side)

    def totals_valid(self) -> bool:
        return not self.validate() and all(
            0 <= self.borne_off(side) <= CHECKERS_PER_SIDE for side in SIDES)

    def mirrored(self) -> "BoardCounts":
        """Sign swap: every signed count flips, bar halves exchange.
        This is what a sign-ambiguous read must let the user choose
        between explicitly; neither is applied by default."""
        return BoardCounts(
            points=[-c for c in self.points],
            bar={"white": self.bar["black"], "black": self.bar["white"]})

    def copy(self) -> "BoardCounts":
        return BoardCounts(points=list(self.points), bar=dict(self.bar))


@dataclass
class ReviewSession:
    """Mandatory review over one read. Completion requires, all
    explicitly from the user: bar halves confirmed, valid totals,
    borne-off counts confirmed by name, on-roll side chosen, and,
    when the sign is ambiguous, the color-to-side assignment
    confirmed. Decline state changes none of this."""

    counts: BoardCounts
    declined: bool
    sign_ambiguous: bool = False
    bar_confirmed: bool = False
    borne_off_confirmed: bool = False
    on_roll: str | None = None
    sign_confirmed: bool = False
    done: bool = False
    _undo: list[BoardCounts] = field(default_factory=list)
    _redo: list[BoardCounts] = field(default_factory=list)

    def _require_open(self) -> None:
        if self.done:
            raise RuntimeError("review done, counts locked")

    def _reset_confirmations(self) -> None:
        # Any count change voids confirmations given against the old
        # counts. Bar confirmation also resets if the bar changed;
        # handled by callers via bar_changed.
        self.borne_off_confirmed = False
        self.on_roll = None

    def correct_point(self, index: int, signed_count: int) -> None:
        self._require_open()
        if not 0 <= index < POINTS:
            raise RuntimeError("point index out of range")
        if not isinstance(signed_count, int) \
                or isinstance(signed_count, bool) \
                or abs(signed_count) > CHECKERS_PER_SIDE:
            raise RuntimeError("signed count out of range")
        self._undo.append(self.counts.copy())
        self._redo.clear()
        self.counts.points[index] = signed_count
        self._reset_confirmations()

    def correct_bar(self, side: str, count: int) -> None:
        self._require_open()
        if side not in SIDES:
            raise RuntimeError("unknown side")
        if not isinstance(count, int) or isinstance(count, bool) \
                or not 0 <= count <= CHECKERS_PER_SIDE:
            raise RuntimeError("bar count out of range")
        self._undo.append(self.counts.copy())
        self._redo.clear()
        self.counts.bar[side] = count
        self.bar_confirmed = False
        self._reset_confirmations()

    def undo(self) -> bool:
        self._require_open()
        if not self._undo:
            return False
        self._redo.append(self.counts.copy())
        self.counts = self._undo.pop()
        self.bar_confirmed = False
        self._reset_confirmations()
        return True

    def redo(self) -> bool:
        self._require_open()
        if not self._redo:
            return False
        self._undo.append(self.counts.copy())
        self.counts = self._redo.pop()
        self.bar_confirmed = False
        self._reset_confirmations()
        return True

    def confirm_bar(self) -> None:
        self._require_open()
        self.bar_confirmed = True

    def confirm_borne_off(self) -> None:
        """Confirm naming the borne-off counts. Blocked while totals
        are invalid: an over-count can never be confirmed away."""
        self._require_open()
        if not self.counts.totals_valid():
            raise RuntimeError("totals invalid, fix counts first")
        self.borne_off_confirmed = True

    def choose_on_roll(self, side: str) -> None:
        self._require_open()
        if side not in SIDES:
            raise RuntimeError("unknown side")
        self.on_roll = side

    def confirm_sign(self, swap: bool) -> None:
        """Resolve sign ambiguity explicitly. swap=True mirrors all
        signed counts and bar halves. Only meaningful when the read
        was sign-ambiguous; a determined sign cannot be flipped here
        (that would be a correction, entered per stack)."""
        self._require_open()
        if not self.sign_ambiguous:
            raise RuntimeError("sign was determined, nothing to confirm")
        if swap:
            self._undo.append(self.counts.copy())
            self._redo.clear()
            self.counts = self.counts.mirrored()
            self.bar_confirmed = False
            self._reset_confirmations()
        self.sign_confirmed = True

    def blockers(self) -> list[str]:
        """Plain reason codes for why completion is blocked. No
        numbers that could be shown as confidence."""
        out = []
        if not self.counts.totals_valid():
            out.append("totals_invalid")
        if not self.bar_confirmed:
            out.append("bar_not_confirmed")
        if not self.borne_off_confirmed:
            out.append("borne_off_not_confirmed")
        if self.on_roll is None:
            out.append("on_roll_not_chosen")
        if self.sign_ambiguous and not self.sign_confirmed:
            out.append("sign_not_confirmed")
        return out

    def can_complete(self) -> bool:
        return not self.done and not self.blockers()

    def complete(self) -> None:
        """The only exit from review. Declined or not, ambiguous or
        not, every blocker must be cleared by explicit user action."""
        self._require_open()
        if self.blockers():
            raise RuntimeError("review blockers remain: "
                               + ",".join(self.blockers()))
        self.done = True
