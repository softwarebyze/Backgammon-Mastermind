#!/usr/bin/env python3
"""Standalone synthetic checks for review_logic plus gate boundaries.

Run: python3 test_review_logic.py
Prints pass counts and exits nonzero on any failure. No repo tooling.
"""
from __future__ import annotations

import math
import random
import sys

from prefill_logic import PrefillSession, Route, Stage, catastrophic_gate
from review_logic import (
    BoardCounts, ReviewSession, bar_escalated, decline_decision,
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


def rect(cx, cy, w, h):
    return ((cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2),
            (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2))


# --- Catastrophic gate boundaries (iter21 thresholds, strict below /
# above semantics: exactly at a catastrophic bound is not catastrophic)
# Note: exact-boundary constructions in float tip catastrophic
# (area 0.08 computes as 0.07999999999999992; edge ratio 6.0 via
# hypot computes above 6). That is the safe direction (decline to
# manual), and the TS port should add a 1e-9 epsilon so boundary
# semantics match the spec text. Tests therefore use just-inside
# values for the warn side.
s = math.sqrt(0.0801)
check("gate_area_just_above_0.08_warn_not_manual",
      catastrophic_gate(rect(0.5, 0.5, s, s)).route is Route.WARN_PREFILL)
s = math.sqrt(0.079)
check("gate_area_just_below_0.08_manual",
      catastrophic_gate(rect(0.5, 0.5, s, s)).route is Route.MANUAL_DEFAULT)
s = math.sqrt(0.9799)
check("gate_area_just_below_0.98_warn_not_manual",
      catastrophic_gate(rect(0.5, 0.5, s, s)).route is Route.WARN_PREFILL)
check("gate_area_above_0.98_manual",
      catastrophic_gate(rect(0.5, 0.5, 0.995, 0.995)).route
      is Route.MANUAL_DEFAULT)
check("gate_edge_ratio_just_below_6_warn_not_manual",
      catastrophic_gate(rect(0.5, 0.5, 0.9, 0.9 / 5.99)).route
      is Route.WARN_PREFILL)
check("gate_edge_ratio_above_6_manual",
      catastrophic_gate(rect(0.5, 0.5, 0.9, 0.9 / 6.01)).route
      is Route.MANUAL_DEFAULT)
g = catastrophic_gate(rect(0.5, 0.5, 0.84, 0.24))  # ratio exactly 3.5
check("gate_edge_ratio_exactly_3.5_no_ratio_warn",
      "edge_ratio_high" not in g.reasons)
g = catastrophic_gate(rect(0.5, 0.5, 0.84, 0.84 / 3.51))
check("gate_edge_ratio_above_3.5_warns",
      g.route is Route.WARN_PREFILL and "edge_ratio_high" in g.reasons)
check("gate_corner_exactly_on_image_edge_not_manual",
      catastrophic_gate(rect(0.5, 0.5, 1.0, 0.8)).route
      is not Route.MANUAL_DEFAULT)
check("gate_corner_epsilon_outside_manual",
      catastrophic_gate(((-1e-9, 0.1), (0.9, 0.1), (0.9, 0.9), (0.1, 0.9)))
      .route is Route.MANUAL_DEFAULT)


def kite(left_angle_deg):
    h = 0.6 * math.tan(math.radians(left_angle_deg / 2))
    return ((0.05, 0.5), (0.65, 0.5 - h), (0.85, 0.5), (0.65, 0.5 + h))


check("gate_angle_25.5_warn_not_manual",
      catastrophic_gate(kite(25.5)).route is Route.WARN_PREFILL)
check("gate_angle_24.5_manual",
      catastrophic_gate(kite(24.5)).route is Route.MANUAL_DEFAULT)
check("gate_angle_50_no_angle_warn",
      "angle_sharp" not in catastrophic_gate(kite(50)).reasons)

# --- Decline gate: min strip conf 0.6, bar margin tau 0.55 (iter16).
# Exactly at either bound does not decline (rule is strictly below);
# epsilon below either bound declines. Tau never replaces the cut.
probs = [0.9] * 26
check("decline_clean_read_not_declined",
      decline_decision(probs, 0.9) == (False, []))
check("decline_min_conf_exactly_0.6_not_declined",
      decline_decision([0.6] + [0.9] * 25, 0.9)[0] is False)
check("decline_min_conf_below_0.6_declines",
      decline_decision([0.599] + [0.9] * 25, 0.9)[0] is True)
check("decline_bar_margin_exactly_tau_not_declined",
      decline_decision(probs, 0.55)[0] is False)
d, reasons = decline_decision(probs, 0.549)
check("decline_bar_margin_below_tau_declines",
      d is True and reasons == ["bar_margin_below_tau"])
d, reasons = decline_decision([0.5] + [0.9] * 25, 0.4)
check("decline_both_reasons_reported", d is True and len(reasons) == 2)
check("decline_tau_alone_never_accepts_low_conf",
      decline_decision([0.59] + [0.99] * 25, 1.0)[0] is True)
check("decline_wrong_strip_count_declines",
      decline_decision([0.99] * 25, 0.99)[0] is True)
check("decline_nan_prob_declines",
      decline_decision([math.nan] + [0.9] * 25, 0.9)[0] is True)
check("decline_prob_above_1_declines",
      decline_decision([1.01] + [0.9] * 25, 0.9)[0] is True)
check("decline_nan_margin_declines",
      decline_decision(probs, math.nan)[0] is True)
check("decline_negative_margin_declines",
      decline_decision(probs, -0.1)[0] is True)

# --- Bar escalation: queue order only, cuts manual 0.38 / auto 0.35.
check("bar_escalation_manual_below_cut", bar_escalated(0.379, "manual"))
check("bar_escalation_manual_at_cut_not_escalated",
      not bar_escalated(0.38, "manual"))
check("bar_escalation_auto_below_cut", bar_escalated(0.349, "auto"))
check("bar_escalation_auto_at_cut_not_escalated",
      not bar_escalated(0.35, "auto"))
check("bar_escalation_malformed_escalates", bar_escalated(math.nan, "auto"))


def start_counts() -> BoardCounts:
    # Standard starting position, signed: white positive.
    pts = [0] * 24
    pts[0], pts[11], pts[16], pts[18] = -2, 5, 3, 5    # black 2, white 13
    pts[23], pts[12], pts[7], pts[5] = 2, -5, -3, -5   # white 2, black 13
    return BoardCounts(points=pts)


# --- Borne-off totals: 15 per side across points, bar, borne off.
c = start_counts()
check("totals_start_borne_off_zero_both",
      c.borne_off("white") == 0 and c.borne_off("black") == 0
      and c.totals_valid())
c = start_counts()
c.points[18] = 2  # three white borne off
check("totals_borne_off_slack_counts", c.borne_off("white") == 3
      and c.totals_valid())
c = start_counts()
c.bar["black"] = 1
c.points[5] = -4  # one black moved to bar, total still 15
check("totals_bar_counts_toward_15", c.borne_off("black") == 0
      and c.totals_valid())
c = start_counts()
c.points[18] = 6  # 16 white on board: over-count, never clamped
check("totals_overcount_negative_borne_off_invalid",
      c.borne_off("white") == -1 and not c.totals_valid())
c = start_counts()
c.bar["white"] = -1
check("totals_negative_bar_invalid", not c.totals_valid())
c = start_counts()
c.points[3] = 16
check("totals_point_over_15_invalid", not c.totals_valid())


def ready_session(**kw) -> ReviewSession:
    r = ReviewSession(counts=start_counts(), declined=True, **kw)
    r.confirm_bar()
    r.confirm_borne_off()
    r.choose_on_roll("white")
    return r


# --- Mandatory review completion blockers.
r = ReviewSession(counts=start_counts(), declined=False)
check("review_non_declined_still_blocked_until_confirms",
      not r.can_complete() and raises(r.complete))
check("review_blockers_named",
      set(r.blockers()) == {"bar_not_confirmed", "borne_off_not_confirmed",
                            "on_roll_not_chosen"})
r = ready_session()
check("review_declined_completes_after_all_confirms",
      r.can_complete())
r.complete()
check("review_done_locked", r.done and raises(lambda: r.correct_point(0, 1))
      and raises(r.undo) and raises(r.complete))
r = ReviewSession(counts=start_counts(), declined=True)
r.counts.points[18] = 6
check("review_overcount_borne_off_confirm_blocked",
      raises(r.confirm_borne_off) and "totals_invalid" in r.blockers())
r = ready_session()
r.correct_point(18, 4)  # one borne off now; stale confirms must reset
check("review_correction_resets_borne_off_and_on_roll",
      not r.borne_off_confirmed and r.on_roll is None
      and not r.can_complete())
r.confirm_borne_off()
r.choose_on_roll("black")
check("review_reconfirm_after_correction_completes",
      r.can_complete() and r.counts.borne_off("white") == 1)
r = ready_session()
r.correct_bar("white", 1)
r.counts.points[18] = 4
check("review_bar_correction_resets_bar_confirm",
      not r.bar_confirmed and "bar_not_confirmed" in r.blockers())
check("review_bad_on_roll_rejected",
      raises(lambda: ReviewSession(start_counts(), True).choose_on_roll("red")))
check("review_bad_correction_rejected",
      raises(lambda: ready_session().correct_point(24, 1))
      and raises(lambda: ready_session().correct_point(0, 16))
      and raises(lambda: ready_session().correct_bar("white", -1)))

# --- Undo / redo correction flow.
r = ReviewSession(counts=start_counts(), declined=True)
check("undo_empty_is_false_not_error", r.undo() is False and r.redo() is False)
r.correct_point(18, 4)
r.correct_point(18, 3)
check("undo_restores_prior_count", r.undo() and r.counts.points[18] == 4)
check("undo_again_restores_original",
      r.undo() and r.counts.points[18] == 5 and r.undo() is False)
check("redo_reapplies", r.redo() and r.counts.points[18] == 4)
r.correct_point(16, 2)  # new correction clears redo
check("new_correction_clears_redo", r.redo() is False)
r2 = ready_session()
r2.correct_point(18, 4)
r2.confirm_borne_off()
r2.choose_on_roll("white")
r2.undo()
check("undo_resets_confirmations",
      not r2.borne_off_confirmed and r2.on_roll is None
      and r2.counts.points[18] == 5)

# --- Sign-ambiguous (Japan kind): no guessed assignment, explicit
# confirm required, swap mirrors every signed count and bar half.
c = start_counts()
c.bar = {"white": 1, "black": 2}
c.points[18] = 4
c.points[5] = -3  # keep both sides at 15 with the bar counts
r = ReviewSession(counts=c, declined=True, sign_ambiguous=True)
r.confirm_bar()
r.confirm_borne_off()
r.choose_on_roll("white")
check("sign_ambiguous_blocks_completion",
      not r.can_complete() and r.blockers() == ["sign_not_confirmed"]
      and raises(r.complete))
before = r.counts.copy()
r.confirm_sign(swap=True)
check("sign_swap_mirrors_points_and_bar",
      r.counts.points == [-x for x in before.points]
      and r.counts.bar == {"white": 2, "black": 1})
check("sign_swap_resets_confirmations",
      not r.bar_confirmed and not r.borne_off_confirmed
      and r.on_roll is None and r.sign_confirmed)
r.confirm_bar()
r.confirm_borne_off()
r.choose_on_roll("black")
check("sign_resolved_completes", r.can_complete())
r = ReviewSession(counts=start_counts(), declined=True, sign_ambiguous=True)
r.confirm_sign(swap=False)
check("sign_confirm_no_swap_keeps_counts",
      r.sign_confirmed and r.counts.points == start_counts().points)
check("sign_confirm_on_determined_sign_rejected",
      raises(lambda: ready_session().confirm_sign(swap=True)))
m = start_counts().mirrored().mirrored()
check("sign_double_mirror_is_identity",
      m.points == start_counts().points and m.bar == start_counts().bar)

# --- Prefill to review handoff: declined and non-declined alike.
GOOD = ((0.10, 0.10), (0.90, 0.10), (0.90, 0.90), (0.10, 0.90))
for declined in (True, False):
    s = PrefillSession.start(GOOD)
    s.confirm_corners(read_declined=declined)
    r = ReviewSession(counts=start_counts(), declined=s.read_declined)
    check(f"handoff_declined_{declined}_review_mandatory",
          s.stage is Stage.REVIEW and not r.can_complete())

# --- Random review sweep: done is unreachable while any blocker
# stands, totals at done are always valid, undo never corrupts shape.
rng = random.Random(20261213)
violations = 0
trials = 4000
for _ in range(trials):
    r = ReviewSession(counts=start_counts(),
                      declined=rng.random() < 0.5,
                      sign_ambiguous=rng.random() < 0.3)
    for _step in range(16):
        action = rng.choice(["correct", "bar", "undo", "redo",
                             "confirm_bar", "confirm_borne", "on_roll",
                             "sign", "complete"])
        try:
            if action == "correct":
                r.correct_point(rng.randrange(24), rng.randint(-6, 6))
            elif action == "bar":
                r.correct_bar(rng.choice(["white", "black"]),
                              rng.randint(0, 3))
            elif action == "undo":
                r.undo()
            elif action == "redo":
                r.redo()
            elif action == "confirm_bar":
                r.confirm_bar()
            elif action == "confirm_borne":
                r.confirm_borne_off()
            elif action == "on_roll":
                r.choose_on_roll(rng.choice(["white", "black"]))
            elif action == "sign":
                r.confirm_sign(swap=rng.random() < 0.5)
            elif action == "complete":
                if r.blockers():
                    violations += 0  # complete must raise, checked below
                    try:
                        r.complete()
                        violations += 1
                    except RuntimeError:
                        pass
                else:
                    r.complete()
        except RuntimeError:
            pass
        if r.done and (r.blockers() or not r.counts.totals_valid()):
            violations += 1
        if len(r.counts.points) != 24:
            violations += 1
check(f"random_review_sweep_{trials}_trials", violations == 0)

print(f"PASS {PASS} FAIL {FAIL}")
if FAILURES:
    print("failures:", ", ".join(FAILURES))
sys.exit(1 if FAIL else 0)
