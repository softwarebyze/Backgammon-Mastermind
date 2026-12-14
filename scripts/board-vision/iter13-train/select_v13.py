#!/usr/bin/env python3
"""Combine synthetic and expanded94 metrics, apply the pre-registered
v13 guardrails, ranking score, and exact preference rule.
Expanded94 is partly development-set. Pristine, unseen, additions,
tilted, all196, and new data were never evaluated or used.
Mandatory review retained, decline 0.6, single-observation bar DP
gamma 2.0, bar head F2e2a275 frozen. Synthetic is not real
accuracy. No em dashes.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CANDIDATES = ([f"B1e{e}a{a}" for e in (1, 2) for a in (10, 20, 30, 40, 50)]
              + [f"B2e{e}a{a}" for e in (1, 2)
                 for a in (10, 20, 30, 40, 50)])


def syn_conf_wrong(train, name):
    total = 0
    for kind in ("synthetic_general", "synthetic_close_pooled",
                 "synthetic_targeted_pooled"):
        for variant in ("id", "auto_jitter"):
            total += train[kind][name][variant]["confident_wrong"]
    return total


def main():
    train = json.load(open(os.path.join(HERE, "train-v13-info.json")))
    exp = json.load(open(os.path.join(
        HERE, "metrics-v13-expanded94.json")))
    rows = {}
    for name in ["v10"] + CANDIDATES:
        exp_name = "v10F2" if name == "v10" else name
        ea = exp["subsets"]["expanded94"]["models"][f"{exp_name}_auto"]
        em = exp["subsets"]["expanded94"]["models"][f"{exp_name}_manual"]
        gen = train["synthetic_general"][name]
        close = train["synthetic_close_pooled"][name]
        targ = train["synthetic_targeted_pooled"][name]
        score = (0.30 * ea["macro_occupied_accuracy"]
                 + 0.20 * ea["macro_per_point"]
                 + 0.20 * close["auto_jitter"]["occupied_accuracy"]
                 + 0.15 * gen["auto_jitter"]["per_point_raw"]
                 + 0.15 * targ["auto_jitter"]["occupied_accuracy"])
        rows[name] = {
            "score": score,
            "synthetic_confident_wrong_pooled": syn_conf_wrong(train, name),
            "synthetic_general": gen,
            "synthetic_close_pooled": close,
            "synthetic_close_by_family":
                train["synthetic_close_by_family"][name],
            "synthetic_targeted_pooled": targ,
            "synthetic_targeted_by_set":
                train["synthetic_targeted_by_set"][name],
            "expanded94_auto_development_set": ea,
            "expanded94_manual_development_set": em,
        }
    base = rows["v10"]
    bea, bem = (base["expanded94_auto_development_set"],
                base["expanded94_manual_development_set"])
    bgen = base["synthetic_general"]["auto_jitter"]
    bclose = base["synthetic_close_pooled"]["auto_jitter"]
    btarg = base["synthetic_targeted_pooled"]["auto_jitter"]
    for name, row in rows.items():
        ea, em = (row["expanded94_auto_development_set"],
                  row["expanded94_manual_development_set"])
        gen = row["synthetic_general"]["auto_jitter"]
        close = row["synthetic_close_pooled"]["auto_jitter"]
        targ = row["synthetic_targeted_pooled"]["auto_jitter"]
        guard = {
            "expanded_auto_exact_at_least_10_development_set":
                ea["exact_count"] >= 10,
            "expanded_auto_exact_at_least_11_preferred_development_set":
                ea["exact_count"] >= 11,
            "expanded_manual_exact_at_least_9_development_set":
                em["exact_count"] >= 9,
            "decline_100_and_confident_wrong_0_expanded_development_set":
                ea["decline_rate"] == 1.0 and em["decline_rate"] == 1.0
                and ea["confident_wrong"] == 0
                and em["confident_wrong"] == 0,
            "synthetic_general_jitter_exact_not_below_v10":
                gen["raw_board_exact_count"]
                >= bgen["raw_board_exact_count"],
            "synthetic_close_jitter_exact_not_below_v10":
                close["raw_board_exact_count"]
                >= bclose["raw_board_exact_count"],
            "synthetic_confident_wrong_not_above_v10":
                row["synthetic_confident_wrong_pooled"]
                <= base["synthetic_confident_wrong_pooled"],
            "loso_macro_pp_and_occ_not_below_v10_development_set":
                ea["macro_per_point"] >= bea["macro_per_point"]
                and ea["macro_occupied_accuracy"]
                >= bea["macro_occupied_accuracy"],
            "expanded_auto_empty_at_least_90.6_development_set":
                ea["empty_accuracy"] >= 0.906,
            "synthetic_general_jitter_empty_within_0.5":
                gen["empty_accuracy"] >= bgen["empty_accuracy"] - 0.005,
            "synthetic_general_jitter_pp_within_0.3":
                gen["per_point_raw"] >= bgen["per_point_raw"] - 0.003,
        }
        row["guardrails"] = guard
        row["guardrails_pass"] = all(
            v for k, v in guard.items()
            if "preferred" not in k)
        row["failed_guardrails"] = [
            k for k, v in guard.items()
            if not v and "preferred" not in k]
        row["score_minus_v10"] = row["score"] - base["score"]
        row["expanded_auto_occupied_minus_v10_development_set"] = (
            ea["occupied_accuracy"] - bea["occupied_accuracy"])
        row["targeted_jitter_occupied_minus_v10"] = (
            targ["occupied_accuracy"] - btarg["occupied_accuracy"])
        row["adoptable_by_preregistration"] = bool(
            name != "v10" and row["guardrails_pass"]
            and row["score_minus_v10"] >= 0.0015
            and row["expanded_auto_occupied_minus_v10_development_set"]
            >= 0
            and row["targeted_jitter_occupied_minus_v10"] > 0)
    ranked = sorted(CANDIDATES, key=lambda n: rows[n]["score"],
                    reverse=True)
    eligible = [n for n in ranked
                if rows[n]["adoptable_by_preregistration"]]
    preferred = [n for n in eligible
                 if rows[n]["expanded94_auto_development_set"]
                 ["exact_count"] >= 11]
    chosen_pool = preferred if preferred else eligible
    chosen = chosen_pool[0] if chosen_pool else None
    out = {
        "note": "Selection only on held-out synthetic plus expanded94 "
                "macro/LOSO; expanded94 partly development-set; "
                "pristine/unseen/additions/tilted/all196/new never "
                "evaluated or used by this worker; honest cells not "
                "spent; mandatory review, decline 0.6, "
                "single-observation bar DP gamma 2.0, bar head "
                "F2e2a275 frozen byte-equal; synthetic is not real "
                "accuracy",
        "preregistration": "PREREGISTRATION-v13.md",
        "baseline": "v10 point head plus bar head F2e2a275 plus bar "
                    "DP gamma 2.0 (v10F2 on expanded94, v10 on "
                    "synthetic)",
        "exact_guardrail": "expanded94 auto exact at least 10/94 hard, "
                           "at least 11/94 preferred by ranking "
                           "restriction (development-set)",
        "score_formula": "0.30 expanded auto macro occupied + 0.20 "
                         "expanded auto macro per-point + 0.20 "
                         "synthetic close jitter occupied + 0.15 "
                         "synthetic general jitter per-point + 0.15 "
                         "synthetic targeted jitter occupied",
        "bar_head_sha256_arrays": train["bar_head_sha256_arrays"],
        "train_info": {k: train[k] for k in (
            "init", "themes", "positions", "boards", "chunk_boards",
            "test_boards", "close_boards_per_family",
            "targeted_boards", "train_rows", "train_jitter_rows",
            "train_chunks", "train_height_hist_unique_boards",
            "test_height_hist", "train_render_seconds",
            "test_render_seconds", "wall_seconds", "candidates",
            "replay")},
        "ranking_by_score": ranked,
        "eligible_adoptable": eligible,
        "eligible_at_least_11_exact": preferred,
        "best_candidate_by_score": ranked[0],
        "chosen_candidate": chosen,
        "recommendation": ("adopt " + chosen if chosen
                           else "reject all, keep v10 point plus "
                                "F2e2a275 bar plus bar DP gamma 2"),
        "models": rows,
    }
    with open(os.path.join(HERE, "metrics-v13.json"), "w") as f:
        json.dump(out, f, indent=1)
    for name in ["v10"] + ranked:
        r = rows[name]
        ea = r["expanded94_auto_development_set"]
        em = r["expanded94_manual_development_set"]
        g = r["synthetic_general"]["auto_jitter"]
        c = r["synthetic_close_pooled"]["auto_jitter"]
        t = r["synthetic_targeted_pooled"]["auto_jitter"]
        print(f"{name} score {r['score']:.4f} d {r['score_minus_v10']:+.4f} "
              f"guard {r['guardrails_pass']} adoptable "
              f"{r['adoptable_by_preregistration']} "
              f"failed {r['failed_guardrails']} | exp auto "
              f"{ea['exact']} pp {100*ea['per_point']:.1f} occ "
              f"{100*ea['occupied_accuracy']:.1f} empty "
              f"{100*ea['empty_accuracy']:.1f} macro "
              f"{100*ea['macro_per_point']:.1f}/"
              f"{100*ea['macro_occupied_accuracy']:.1f} loso-pp "
              f"{100*ea['loso_macro_pp_min']:.1f}-"
              f"{100*ea['loso_macro_pp_max']:.1f} loso-occ "
              f"{100*ea['loso_macro_occ_min']:.1f}-"
              f"{100*ea['loso_macro_occ_max']:.1f} flips "
              f"{ea['sign_flips']} corr {ea['mean_corrections']:.2f} | "
              f"exp man {em['exact']} pp {100*em['per_point']:.1f} occ "
              f"{100*em['occupied_accuracy']:.1f} | syn gen jit pp "
              f"{100*g['per_point_raw']:.1f} occ "
              f"{100*g['occupied_accuracy']:.1f} exact "
              f"{g['raw_board_exact_count']}/{g['boards']} | close jit "
              f"pp {100*c['per_point_raw']:.1f} occ "
              f"{100*c['occupied_accuracy']:.1f} exact "
              f"{c['raw_board_exact_count']}/{c['boards']} | targ jit "
              f"pp {100*t['per_point_raw']:.1f} occ "
              f"{100*t['occupied_accuracy']:.1f} exact "
              f"{t['raw_board_exact_count']}/{t['boards']} | syn "
              f"conf-wrong {r['synthetic_confident_wrong_pooled']}")
    print("recommendation", out["recommendation"])


if __name__ == "__main__":
    main()
