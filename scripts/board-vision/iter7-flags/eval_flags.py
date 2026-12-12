"""Iteration 7 flag evaluation.

Re-derives two-tier strip flag thresholds by leave-one-source-out
(LOSO) on the expanded 93 development frames (v6 chosen
probabilities, strips 0 to 25: 24 points plus 2 bar), then applies
the fixed final thresholds to expanded93, pristine15, and all108.
Pristine15 is never used for threshold selection. Frames are local
only. Mandatory Board/Photo review is retained throughout: flags
order attention, they do not accept boards.

Protocols, matching iteration 6 calibration:
  priority tier: threshold maximizing strip-level F1 for catching
    wrong strips (flag when chosen_prob < t).
  needs-check tier: threshold maximizing precision subject to
    recall of wrong strips at least 0.90.
Final threshold per corner mode is the median LOSO fold threshold,
rounded to two decimals. Pooled LOSO held-out metrics apply each
fold's own thresholds to its held-out source.
"""

import json
import math
import os
import random
import statistics
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flags import (  # noqa: E402
    DEFAULT_THRESHOLDS_BY_CORNER_MODE,
    NEEDS_CHECK,
    PRIORITY_CHECK,
    UNFLAGGED,
    FlagThresholds,
    flag_strips,
)

HERE = os.path.dirname(os.path.abspath(__file__))
COMBINED = os.path.expanduser(
    "~/workspace/board-vision-sim-loop/iter6-combined")
PRISTINE_SOURCES = {"n4vUXc_UE6k", "QpmQhMLfMMA", "GmqfY2a1qjU",
                    "bPJNa7LZCIc"}
MODES = {
    "auto": "per-frame-v6-auto-108.jsonl",
    "manual_refit": "per-frame-v6-manual_refit-108.jsonl",
}
# Iteration 6 v5 thresholds, for the transfer check only.
ITER6_THRESHOLDS = {
    "auto": FlagThresholds(priority=0.62, needs_check=0.88),
    "manual_refit": FlagThresholds(priority=0.71, needs_check=0.91),
}


def load_rows(mode):
    path = os.path.join(COMBINED, MODES[mode])
    rows = [json.loads(line) for line in open(path)]
    for r in rows:
        assert len(r["pred"]) == 28 and len(r["chosen_prob"]) == 28
        wrong = [i for i in range(26) if r["pred"][i] != r["truth"][i]]
        assert wrong == r["wrong_strips26"], (mode, r["frame"])
        r["split"] = ("pristine15" if r["source_id"] in PRISTINE_SOURCES
                      else "expanded93")
    return rows


def percentile(values, q):
    if not values:
        return None
    s = sorted(values)
    k = (len(s) - 1) * q
    lo, hi = math.floor(k), math.ceil(k)
    if lo == hi:
        return float(s[int(k)])
    return float(s[lo] * (hi - k) + s[hi] * (k - lo))


def safe_div(a, b):
    return a / b if b else None


def select_threshold(strips, protocol):
    """strips: list of (prob, wrong). Flag prob < t.

    Candidate thresholds are the unique probabilities, as in
    iteration 6. Efficient sorted-cumulative scan.
    """
    ordered = sorted(strips)
    total_wrong = sum(1 for _, w in ordered if w)
    n = len(ordered)
    best = None
    tp = 0
    i = 0
    # Group equal probabilities: flagging prob < t excludes the
    # group at t itself, so evaluate before adding each group.
    while i < n:
        t = ordered[i][0]
        flagged = i
        if 0 < flagged < n and total_wrong:
            prec = tp / flagged
            rec = tp / total_wrong
            if protocol == "f1":
                f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
                key = (f1, prec)
            elif protocol == "recall90":
                key = (prec, rec) if rec >= 0.90 else None
            else:
                raise ValueError(protocol)
            if key is not None and (best is None or key > best[0]):
                best = (key, t)
        while i < n and ordered[i][0] == t:
            tp += 1 if ordered[i][1] else 0
            i += 1
    return None if best is None else best[1]


def tier_of(prob, thresholds):
    if prob < thresholds.priority:
        return PRIORITY_CHECK
    if prob < thresholds.needs_check:
        return NEEDS_CHECK
    return UNFLAGGED


def auc_wrong(rows):
    """AUC of low chosen_prob as a wrong-strip detector."""
    pos = [r["chosen_prob"][i] for r in rows
           for i in r["wrong_strips26"]]
    wrong_set = [set(r["wrong_strips26"]) for r in rows]
    neg = [r["chosen_prob"][i] for r, ws in zip(rows, wrong_set)
           for i in range(26) if i not in ws]
    if not pos or not neg:
        return None
    # Rank based, ties at 0.5. Score is -prob (higher means wrong).
    combined = sorted([(-p, 1) for p in pos] + [(-p, 0) for p in neg])
    rank_sum_pos = 0.0
    i = 0
    while i < len(combined):
        j = i
        while j < len(combined) and combined[j][0] == combined[i][0]:
            j += 1
        avg_rank = (i + 1 + j) / 2.0
        rank_sum_pos += avg_rank * sum(c[1] for c in combined[i:j])
        i = j
    return ((rank_sum_pos - len(pos) * (len(pos) + 1) / 2.0)
            / (len(pos) * len(neg)))


def metrics(rows, thresholds):
    """Full flag metrics for a set of frames at fixed thresholds.

    Also accepts per-row thresholds when `thresholds` is a dict
    keyed by (source_id, frame); used for pooled LOSO.
    """
    n = len(rows)
    total_wrong = sum(len(r["wrong_strips26"]) for r in rows)
    tiers = {}
    for name in (PRIORITY_CHECK, NEEDS_CHECK, UNFLAGGED):
        tiers[name] = {"strips": 0, "wrong": 0}
    per_board = []
    kind = {"point": {"strips": 0, "wrong": 0, "flagged": 0,
                      "flagged_wrong": 0},
            "bar": {"strips": 0, "wrong": 0, "flagged": 0,
                    "flagged_wrong": 0}}
    for r in rows:
        th = (thresholds[(r["source_id"], r["frame"])]
              if isinstance(thresholds, dict) else thresholds)
        ws = set(r["wrong_strips26"])
        board = Counter()
        board_wrong = Counter()
        for i in range(26):
            tier = tier_of(r["chosen_prob"][i], th)
            wrong = i in ws
            tiers[tier]["strips"] += 1
            tiers[tier]["wrong"] += 1 if wrong else 0
            board[tier] += 1
            board_wrong[tier] += 1 if wrong else 0
            k = "point" if i < 24 else "bar"
            kind[k]["strips"] += 1
            kind[k]["wrong"] += 1 if wrong else 0
            if tier != UNFLAGGED:
                kind[k]["flagged"] += 1
                kind[k]["flagged_wrong"] += 1 if wrong else 0
        per_board.append({
            "priority_flags": board[PRIORITY_CHECK],
            "needs_flags_exclusive": board[NEEDS_CHECK],
            "combined_flags": board[PRIORITY_CHECK] + board[NEEDS_CHECK],
            "unflagged": board[UNFLAGGED],
            "wrong_total": len(ws),
            "wrong_priority": board_wrong[PRIORITY_CHECK],
            "wrong_needs_exclusive": board_wrong[NEEDS_CHECK],
            "wrong_unflagged_residual": board_wrong[UNFLAGGED],
            "exact_original": len(ws) == 0,
        })

    def tier_block(name, cumulative_wrong, cumulative_strips):
        t = tiers[name]
        return {
            "strips": t["strips"],
            "wrong": t["wrong"],
            "precision_exclusive": safe_div(t["wrong"], t["strips"]),
            "recall_contribution": safe_div(t["wrong"], total_wrong),
            "flags_per_board_mean": t["strips"] / n if n else None,
            "cumulative_strips": cumulative_strips,
            "cumulative_wrong": cumulative_wrong,
            "precision_cumulative": safe_div(cumulative_wrong,
                                             cumulative_strips),
            "recall_cumulative": safe_div(cumulative_wrong, total_wrong),
        }

    pri = tiers[PRIORITY_CHECK]
    nee = tiers[NEEDS_CHECK]
    unf = tiers[UNFLAGGED]
    combined_strips = pri["strips"] + nee["strips"]
    combined_wrong = pri["wrong"] + nee["wrong"]

    def board_stats(key):
        vals = [b[key] for b in per_board]
        return {
            "mean": statistics.mean(vals) if vals else None,
            "median": statistics.median(vals) if vals else None,
            "p90": percentile(vals, 0.9),
            "max": max(vals) if vals else None,
        }

    residual = [b["wrong_unflagged_residual"] for b in per_board]
    residual_after_priority = [
        b["wrong_total"] - b["wrong_priority"] for b in per_board]
    exact_original = sum(b["exact_original"] for b in per_board)
    exact_after_combined = sum(1 for x in residual if x == 0)
    exact_after_priority = sum(
        1 for x in residual_after_priority if x == 0)

    burden = {
        "check_all_26_per_board": 26,
        "pass1_priority_checks_per_board": board_stats("priority_flags"),
        "pass2_needs_additional_checks_per_board":
            board_stats("needs_flags_exclusive"),
        "combined_checks_per_board": board_stats("combined_flags"),
        "unflagged_not_queued_per_board": board_stats("unflagged"),
        "combined_fraction_of_26": safe_div(combined_strips, 26 * n),
        "priority_fraction_of_26": safe_div(pri["strips"], 26 * n),
        "checks_saved_vs_all26_per_board":
            (26 - combined_strips / n) if n else None,
        "corrections_captured_pass1_per_board":
            pri["wrong"] / n if n else None,
        "corrections_captured_pass2_additional_per_board":
            nee["wrong"] / n if n else None,
        "corrections_captured_combined_per_board":
            combined_wrong / n if n else None,
        "checks_per_correction_captured_priority":
            safe_div(pri["strips"], pri["wrong"]),
        "checks_per_correction_captured_needs_exclusive":
            safe_div(nee["strips"], nee["wrong"]),
        "checks_per_correction_captured_combined":
            safe_div(combined_strips, combined_wrong),
        "checks_per_correction_checking_all26":
            safe_div(26 * n, total_wrong),
    }

    return {
        "n_boards": n,
        "n_sources": len({r["source_id"] for r in rows}),
        "n_strips": 26 * n,
        "wrong_strips": total_wrong,
        "wrong_strip_base_rate": safe_div(total_wrong, 26 * n),
        "mean_corrections_needed_per_board":
            total_wrong / n if n else None,
        "exact_original_boards": exact_original,
        "exact_original_rate": safe_div(exact_original, n),
        "auc_low_prob_detects_wrong": auc_wrong(rows),
        "priority": tier_block(PRIORITY_CHECK, pri["wrong"],
                               pri["strips"]),
        "needs_check_exclusive": tier_block(
            NEEDS_CHECK, combined_wrong, combined_strips),
        "combined_flagged": {
            "strips": combined_strips,
            "wrong": combined_wrong,
            "precision": safe_div(combined_wrong, combined_strips),
            "recall": safe_div(combined_wrong, total_wrong),
            "flags_per_board_mean":
                combined_strips / n if n else None,
        },
        "unflagged": {
            "strips": unf["strips"],
            "wrong_residual": unf["wrong"],
            "unflagged_accuracy": safe_div(
                unf["strips"] - unf["wrong"], unf["strips"]),
            "residual_errors_per_board_mean":
                unf["wrong"] / n if n else None,
            "residual_distribution_boards": dict(sorted(
                Counter(residual).items())),
            "boards_with_any_residual":
                sum(1 for x in residual if x > 0),
        },
        "perfect_correction_of_flagged_only": {
            "exact_after_priority_only_boards": exact_after_priority,
            "exact_after_priority_only_rate":
                safe_div(exact_after_priority, n),
            "exact_after_combined_boards": exact_after_combined,
            "exact_after_combined_rate":
                safe_div(exact_after_combined, n),
            "boards_made_exact_by_combined_correction":
                exact_after_combined - exact_original,
            "residual_after_priority_per_board_mean":
                statistics.mean(residual_after_priority) if n else None,
        },
        "burden": burden,
        "by_kind_combined": {
            k: {**v,
                "precision": safe_div(v["flagged_wrong"], v["flagged"]),
                "recall": safe_div(v["flagged_wrong"], v["wrong"]),
                "flags_per_board_mean":
                    v["flagged"] / n if n else None}
            for k, v in kind.items()
        },
    }


def loso(rows_expanded):
    """LOSO threshold derivation on expanded93 for one corner mode."""
    sources = sorted({r["source_id"] for r in rows_expanded})
    folds = []
    fold_thresholds = {}
    for held in sources:
        train = [(r["chosen_prob"][i], i in set(r["wrong_strips26"]))
                 for r in rows_expanded if r["source_id"] != held
                 for i in range(26)]
        t_pri = select_threshold(train, "f1")
        t_nee = select_threshold(train, "recall90")
        folds.append({"held_out_source": held,
                      "priority_threshold": t_pri,
                      "needs_check_threshold": t_nee,
                      "n_held_boards": sum(
                          1 for r in rows_expanded
                          if r["source_id"] == held)})
        th = FlagThresholds(priority=t_pri, needs_check=t_nee)
        for r in rows_expanded:
            if r["source_id"] == held:
                fold_thresholds[(r["source_id"], r["frame"])] = th

    def summarize(key):
        vals = [f[key] for f in folds]
        return {
            "median": statistics.median(vals),
            "min": min(vals),
            "max": max(vals),
            "q1": percentile(vals, 0.25),
            "q3": percentile(vals, 0.75),
            "rounded_2dp": round(statistics.median(vals), 2),
            "rounded_3dp": round(statistics.median(vals), 3),
        }

    return {
        "folds": folds,
        "priority_threshold_summary": summarize("priority_threshold"),
        "needs_check_threshold_summary":
            summarize("needs_check_threshold"),
        "pooled_held_out_metrics": metrics(rows_expanded,
                                           fold_thresholds),
    }


def cluster_bootstrap(rows, thresholds, reps=2000, seed=20261212):
    """Source-cluster bootstrap CIs for combined precision/recall
    and residual per board. Descriptive, small source count."""
    by_source = defaultdict(list)
    for r in rows:
        by_source[r["source_id"]].append(r)
    sources = sorted(by_source)
    agg = {}
    for s in sources:
        m = metrics(by_source[s], thresholds)
        agg[s] = {
            "boards": m["n_boards"],
            "flagged": m["combined_flagged"]["strips"],
            "flagged_wrong": m["combined_flagged"]["wrong"],
            "wrong": m["wrong_strips"],
            "residual": m["unflagged"]["wrong_residual"],
            "pri_flagged": m["priority"]["strips"],
            "pri_wrong": m["priority"]["wrong"],
        }
    rng = random.Random(seed)
    samples = defaultdict(list)
    for _ in range(reps):
        pick = [rng.choice(sources) for _ in sources]
        tot = {k: sum(agg[s][k] for s in pick) for k in agg[sources[0]]}
        samples["combined_precision"].append(
            safe_div(tot["flagged_wrong"], tot["flagged"]))
        samples["combined_recall"].append(
            safe_div(tot["flagged_wrong"], tot["wrong"]))
        samples["priority_precision"].append(
            safe_div(tot["pri_wrong"], tot["pri_flagged"]))
        samples["priority_recall"].append(
            safe_div(tot["pri_wrong"], tot["wrong"]))
        samples["residual_per_board"].append(
            tot["residual"] / tot["boards"])
        samples["flags_per_board"].append(tot["flagged"] / tot["boards"])
    return {
        k: {"ci95_low": percentile(v, 0.025),
            "ci95_high": percentile(v, 0.975)}
        for k, v in samples.items()
    }


def per_source(rows, thresholds):
    out = {}
    for s in sorted({r["source_id"] for r in rows}):
        sub = [r for r in rows if r["source_id"] == s]
        m = metrics(sub, thresholds)
        out[s] = {
            "split": sub[0]["split"],
            "n_boards": m["n_boards"],
            "wrong_strips": m["wrong_strips"],
            "mean_corrections_per_board":
                m["mean_corrections_needed_per_board"],
            "exact_original_boards": m["exact_original_boards"],
            "priority_precision": m["priority"]["precision_cumulative"],
            "priority_recall": m["priority"]["recall_cumulative"],
            "priority_flags_per_board":
                m["priority"]["flags_per_board_mean"],
            "combined_precision": m["combined_flagged"]["precision"],
            "combined_recall": m["combined_flagged"]["recall"],
            "combined_flags_per_board":
                m["combined_flagged"]["flags_per_board_mean"],
            "residual_errors_per_board":
                m["unflagged"]["residual_errors_per_board_mean"],
            "unflagged_accuracy": m["unflagged"]["unflagged_accuracy"],
            "exact_after_combined_correction_boards":
                m["perfect_correction_of_flagged_only"][
                    "exact_after_combined_boards"],
            "auc_low_prob_detects_wrong":
                m["auc_low_prob_detects_wrong"],
        }
    return out


def main():
    result = {
        "iteration": 7,
        "worker": "C review flags product",
        "inputs": {
            mode: f"iter6-combined/{fn}" for mode, fn in MODES.items()
        },
        "input_fields": (
            "per-frame v6 jsonl: source_id, frame, corners_origin, "
            "decode, pred[28], truth[28], chosen_prob[28], "
            "wrong_strips26. Strips 0 to 23 points, 24 to 25 bar, "
            "26 to 27 tray (chosen_prob 1.0, excluded). No "
            "probs_label in these files; flags use chosen_prob, "
            "the probability of the DP-chosen label."),
        "pristine_sources": sorted(PRISTINE_SOURCES),
        "protocol": (
            "LOSO on expanded93 only. Priority threshold maximizes "
            "F1, needs-check maximizes precision subject to recall "
            "at least 0.90, candidates are unique chosen_prob "
            "values, flag when chosen_prob < t. Final threshold is "
            "the median fold threshold rounded to two decimals. "
            "Pristine15 evaluated once with thresholds fixed."),
        "development_set_flags": (
            "expanded93 is development-set: v6 phase selection and "
            "auto corner weights used original77, and flag "
            "thresholds are derived from expanded93 by LOSO. "
            "Pooled LOSO held-out metrics remove the held source "
            "from threshold selection only. pristine15 auto is the "
            "cleanest transfer test. pristine15 manual corners are "
            "rough per-source estimates, so pristine manual flag "
            "numbers measure corner quality as much as flags."),
        "modes": {},
    }
    per_frame_out = []

    for mode in MODES:
        rows = load_rows(mode)
        expanded = [r for r in rows if r["split"] == "expanded93"]
        pristine = [r for r in rows if r["split"] == "pristine15"]
        lo = loso(expanded)
        final = DEFAULT_THRESHOLDS_BY_CORNER_MODE[mode]
        # Guard: flags.py defaults must equal the LOSO medians
        # rounded to two decimals, or this script fails loudly.
        assert final.priority == lo["priority_threshold_summary"][
            "rounded_2dp"], (mode, final, lo["priority_threshold_summary"])
        assert final.needs_check == lo["needs_check_threshold_summary"][
            "rounded_2dp"], (mode, final,
                             lo["needs_check_threshold_summary"])
        raw_median = FlagThresholds(
            priority=lo["priority_threshold_summary"]["median"],
            needs_check=lo["needs_check_threshold_summary"]["median"])

        mode_out = {
            "loso_expanded93": lo,
            "final_thresholds": {"priority": final.priority,
                                 "needs_check": final.needs_check},
            "expanded93_final_thresholds": metrics(expanded, final),
            "expanded93_raw_median_thresholds": metrics(expanded,
                                                        raw_median),
            "expanded93_iter6_v5_thresholds_transfer_check": metrics(
                expanded, ITER6_THRESHOLDS[mode]),
            "pristine15_final_thresholds_fixed": metrics(pristine,
                                                         final),
            "all108_final_thresholds": metrics(rows, final),
            "expanded93_cluster_bootstrap_ci95": cluster_bootstrap(
                expanded, final),
            "per_source_all108": per_source(rows, final),
        }
        result["modes"][mode] = mode_out

        for r in rows:
            flagged = flag_strips(r["chosen_prob"][:26],
                                  thresholds=final, corner_mode=mode,
                                  predictions=r["pred"][:26])
            ws = set(r["wrong_strips26"])
            per_frame_out.append({
                "corner_mode": mode,
                "split": r["split"],
                "source_id": r["source_id"],
                "frame": r["frame"],
                "thresholds": flagged["thresholds"],
                "summary": flagged["summary"],
                "correction_queue": flagged["correction_queue"],
                "strips": [
                    {**s, "truth": r["truth"][s["strip_index"]],
                     "wrong": s["strip_index"] in ws}
                    for s in flagged["strips"]
                ],
                "wrong_strips26": r["wrong_strips26"],
                "exact_original": len(ws) == 0,
            })

    with open(os.path.join(HERE, "metrics-flags-iter7.json"), "w") as f:
        json.dump(result, f, indent=1)
    with open(os.path.join(HERE, "per-frame-flags-iter7.jsonl"),
              "w") as f:
        for row in per_frame_out:
            f.write(json.dumps(row) + "\n")

    for mode in MODES:
        m = result["modes"][mode]
        print(mode, "final", m["final_thresholds"])
        for split in ("expanded93_final_thresholds",
                      "pristine15_final_thresholds_fixed",
                      "all108_final_thresholds"):
            x = m[split]
            print(
                f"  {split}: pri prec "
                f"{x['priority']['precision_cumulative']:.3f} rec "
                f"{x['priority']['recall_cumulative']:.3f} flags/bd "
                f"{x['priority']['flags_per_board_mean']:.2f} | comb "
                f"prec {x['combined_flagged']['precision']:.3f} rec "
                f"{x['combined_flagged']['recall']:.3f} flags/bd "
                f"{x['combined_flagged']['flags_per_board_mean']:.2f} | "
                f"resid/bd "
                f"{x['unflagged']['residual_errors_per_board_mean']:.2f} "
                f"exact-after "
                f"{x['perfect_correction_of_flagged_only']['exact_after_combined_boards']}"
                f"/{x['n_boards']}")
        lo = m["loso_expanded93"]["pooled_held_out_metrics"]
        print(f"  pooled LOSO held-out: pri prec "
              f"{lo['priority']['precision_cumulative']:.3f} rec "
              f"{lo['priority']['recall_cumulative']:.3f} | comb prec "
              f"{lo['combined_flagged']['precision']:.3f} rec "
              f"{lo['combined_flagged']['recall']:.3f} flags/bd "
              f"{lo['combined_flagged']['flags_per_board_mean']:.2f}")


if __name__ == "__main__":
    main()
