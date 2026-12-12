"""Two-tier strip flags for mandatory Board/Photo review.

Iteration 7, Backgammon Mastermind board vision loop.

Flags focus the mandatory human review. They never auto-accept a
board, never mark a strip as verified, and never replace the
Board/Photo review step in PR #397. An unflagged strip is only a
strip the model was comparatively confident about; measured
unflagged strips are still wrong at a material rate (see
RESULTS-flags-iter7.md), so the review screen must keep every
strip editable and must not label unflagged strips as checked.

Input is the chosen-label probability for each of the 26 strips
(24 points plus 2 bar strips, in reader strip order), or the full
per-strip label probability distributions. Strip indices are reader
strip indices, not board point numbers: the caller maps a strip
index to a board location through the same geometry it used to cut
the strips. Do not assume strip i is point i + 1.

Thresholds were re-derived by leave-one-source-out on the expanded
93 development frames with v6 chosen probabilities (priority:
F1-optimal protocol; needs-check: recall-90 protocol), taking the
median fold threshold per corner mode, rounded to two decimals.
They are much lower than the iteration 6 v5 thresholds because v6
chosen probabilities run lower. Do not reuse v5 thresholds on v6
probabilities, and re-derive thresholds whenever the model or its
temperature changes.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

PRIORITY_CHECK = "priority-check"
NEEDS_CHECK = "needs-check"
UNFLAGGED = "unflagged"

N_STRIPS = 26
N_POINTS = 24


@dataclass(frozen=True)
class FlagThresholds:
    """Flag a strip priority-check below `priority`, needs-check
    below `needs_check` (and at or above `priority`)."""

    priority: float
    needs_check: float

    def __post_init__(self) -> None:
        if not (0.0 <= self.priority < self.needs_check <= 1.0):
            raise ValueError(
                "need 0 <= priority < needs_check <= 1, got "
                f"priority={self.priority}, needs_check={self.needs_check}"
            )


# Median LOSO fold thresholds on expanded93, v6, strips26.
# Auto corners are the product path; manual_refit is the diagnostic
# refit-corner path. See RESULTS-flags-iter7.md for fold ranges.
DEFAULT_THRESHOLDS_BY_CORNER_MODE = {
    "auto": FlagThresholds(priority=0.49, needs_check=0.74),
    "manual_refit": FlagThresholds(priority=0.52, needs_check=0.75),
}
DEFAULT_THRESHOLDS = DEFAULT_THRESHOLDS_BY_CORNER_MODE["auto"]


def tier_for_prob(prob: float, thresholds: FlagThresholds) -> str:
    if prob < thresholds.priority:
        return PRIORITY_CHECK
    if prob < thresholds.needs_check:
        return NEEDS_CHECK
    return UNFLAGGED


def _validate_probs(chosen_probs) -> list:
    probs = [float(p) for p in chosen_probs]
    if len(probs) != N_STRIPS:
        raise ValueError(
            f"expected {N_STRIPS} strip probabilities (24 points + 2 bar), "
            f"got {len(probs)}; slice tray strips off before calling"
        )
    for i, p in enumerate(probs):
        if not math.isfinite(p) or not (0.0 <= p <= 1.0):
            raise ValueError(f"strip {i} probability out of range: {p}")
    return probs


def flag_strips(chosen_probs, thresholds=None, corner_mode="auto",
                predictions=None):
    """Flag 26 strips from chosen-label probabilities.

    Returns a dict with:
      strips: per-strip dicts in strip order, each with strip_index,
        kind ("point" or "bar"), chosen_prob, tier, queue_rank
        (0-based position in the correction queue, or None), and
        prediction when `predictions` was supplied.
      correction_queue: strip indices to check first, priority tier
        first, each tier ordered by ascending chosen_prob (least
        confident first), ties by strip index. Needs-check strips
        follow in the same order. Unflagged strips are not queued,
        but they remain part of mandatory review.
      summary: counts per tier, queue length, mean/min chosen_prob,
        expected wrong strips under the probabilities (sum of
        1 - p; a ranking aid only, badly overestimates the true
        count for v6, mean 10.94 against 6.11 actual on
        expanded93 auto, so never display it as an expected
        correction count), and the standing review requirements.
    """
    if thresholds is None:
        try:
            thresholds = DEFAULT_THRESHOLDS_BY_CORNER_MODE[corner_mode]
        except KeyError:
            raise ValueError(f"unknown corner_mode: {corner_mode!r}") from None
    probs = _validate_probs(chosen_probs)
    if predictions is not None and len(predictions) != N_STRIPS:
        raise ValueError(
            f"expected {N_STRIPS} predictions, got {len(predictions)}")

    strips = []
    for i, p in enumerate(probs):
        strip = {
            "strip_index": i,
            "kind": "point" if i < N_POINTS else "bar",
            "chosen_prob": p,
            "tier": tier_for_prob(p, thresholds),
            "queue_rank": None,
        }
        if predictions is not None:
            strip["prediction"] = predictions[i]
        strips.append(strip)

    queue = sorted(
        (s for s in strips if s["tier"] != UNFLAGGED),
        key=lambda s: (0 if s["tier"] == PRIORITY_CHECK else 1,
                       s["chosen_prob"], s["strip_index"]),
    )
    for rank, strip in enumerate(queue):
        strip["queue_rank"] = rank

    counts = {PRIORITY_CHECK: 0, NEEDS_CHECK: 0, UNFLAGGED: 0}
    for strip in strips:
        counts[strip["tier"]] += 1

    return {
        "thresholds": {
            "priority": thresholds.priority,
            "needs_check": thresholds.needs_check,
            "corner_mode": corner_mode,
        },
        "strips": strips,
        "correction_queue": [s["strip_index"] for s in queue],
        "summary": {
            "n_strips": N_STRIPS,
            "counts": counts,
            "queue_length": len(queue),
            "mean_chosen_prob": sum(probs) / len(probs),
            "min_chosen_prob": min(probs),
            "expected_wrong_strips": sum(1.0 - p for p in probs),
            # Standing product rules, restated in every output so a
            # consumer cannot mistake flags for acceptance.
            "review_required": True,
            "auto_accept": False,
            "unflagged_means_verified": False,
        },
    }


def chosen_probs_from_label_probs(probs_label, chosen_labels=None,
                                  label_values=None):
    """Extract chosen-label probabilities from full distributions.

    `probs_label` is one entry per strip. Each entry is either a
    dict mapping label to probability, or a sequence of
    probabilities aligned with `label_values`. When
    `chosen_labels` is given (for example the totals-DP decode,
    which can differ from the per-strip argmax), the probability of
    the chosen label is used; otherwise the argmax probability is
    used. Missing labels count as probability 0.
    """
    if len(probs_label) != N_STRIPS:
        raise ValueError(
            f"expected {N_STRIPS} strips, got {len(probs_label)}")
    if chosen_labels is not None and len(chosen_labels) != N_STRIPS:
        raise ValueError(
            f"expected {N_STRIPS} chosen labels, got {len(chosen_labels)}")

    probs = []
    for i, entry in enumerate(probs_label):
        if isinstance(entry, dict):
            dist = {label: float(p) for label, p in entry.items()}
        else:
            if label_values is None:
                raise ValueError(
                    "label_values is required for sequence distributions")
            values = list(entry)
            if len(values) != len(label_values):
                raise ValueError(
                    f"strip {i}: {len(values)} probabilities for "
                    f"{len(label_values)} label values")
            dist = {label: float(p)
                    for label, p in zip(label_values, values)}
        if not dist:
            raise ValueError(f"strip {i}: empty distribution")
        if chosen_labels is None:
            probs.append(max(dist.values()))
        else:
            probs.append(dist.get(chosen_labels[i], 0.0))
    return _validate_probs(probs)


def flag_label_probs(probs_label, chosen_labels=None, label_values=None,
                     thresholds=None, corner_mode="auto"):
    """flag_strips() starting from full per-strip distributions."""
    probs = chosen_probs_from_label_probs(
        probs_label, chosen_labels=chosen_labels,
        label_values=label_values)
    predictions = list(chosen_labels) if chosen_labels is not None else None
    return flag_strips(probs, thresholds=thresholds,
                       corner_mode=corner_mode, predictions=predictions)


def _self_test() -> None:
    # Boundary behavior: below priority, at priority, below
    # needs-check, at needs-check, confident.
    probs = [0.10, 0.49, 0.60, 0.74, 0.99] + [0.95] * 21
    out = flag_strips(probs, corner_mode="auto")
    tiers = [s["tier"] for s in out["strips"][:5]]
    assert tiers == [PRIORITY_CHECK, NEEDS_CHECK, NEEDS_CHECK,
                     UNFLAGGED, UNFLAGGED], tiers
    # Queue: priority first, then needs-check by ascending prob.
    assert out["correction_queue"] == [0, 1, 2], out["correction_queue"]
    assert out["summary"]["counts"] == {
        PRIORITY_CHECK: 1, NEEDS_CHECK: 2, UNFLAGGED: 23}
    assert out["summary"]["review_required"] is True
    assert out["summary"]["auto_accept"] is False
    assert out["summary"]["unflagged_means_verified"] is False
    assert out["strips"][24]["kind"] == "bar"
    assert out["strips"][0]["queue_rank"] == 0
    assert out["strips"][4]["queue_rank"] is None

    # Manual refit thresholds differ from auto.
    out_manual = flag_strips([0.50] + [0.95] * 25,
                             corner_mode="manual_refit")
    assert out_manual["strips"][0]["tier"] == PRIORITY_CHECK
    out_auto = flag_strips([0.50] + [0.95] * 25, corner_mode="auto")
    assert out_auto["strips"][0]["tier"] == NEEDS_CHECK

    # Full distributions, DP-chosen label differing from argmax.
    dists = [{0: 0.8, 2: 0.2}] + [{0: 0.9, 1: 0.1}] * 25
    chosen = [2] + [0] * 25
    out_dp = flag_label_probs(dists, chosen_labels=chosen)
    assert out_dp["strips"][0]["chosen_prob"] == 0.2
    assert out_dp["strips"][0]["tier"] == PRIORITY_CHECK
    assert out_dp["strips"][0]["prediction"] == 2
    out_argmax = flag_label_probs(dists)
    assert out_argmax["strips"][0]["chosen_prob"] == 0.8
    assert out_argmax["strips"][0]["tier"] == UNFLAGGED

    # Sequence distributions with label values.
    seq = [[0.1, 0.3, 0.6]] + [[0.9, 0.05, 0.05]] * 25
    out_seq = flag_label_probs(seq, chosen_labels=[-1] + [0] * 25,
                               label_values=[-1, 0, 1])
    assert out_seq["strips"][0]["chosen_prob"] == 0.1

    # Validation.
    for bad in ([0.5] * 25, [0.5] * 27, [1.5] + [0.5] * 25,
                [float("nan")] + [0.5] * 25):
        try:
            flag_strips(bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"accepted bad input {bad[:3]}")
    try:
        FlagThresholds(priority=0.8, needs_check=0.7)
    except ValueError:
        pass
    else:
        raise AssertionError("accepted inverted thresholds")

    print("flags.py self-test passed")


if __name__ == "__main__":
    import sys

    if "--self-test" in sys.argv:
        _self_test()
    else:
        print(__doc__)
