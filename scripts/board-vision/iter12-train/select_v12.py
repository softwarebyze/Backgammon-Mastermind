#!/usr/bin/env python3
"""Combine synthetic and expanded94 metrics, apply the pre-registered
v12 selection score, exact guardrail, and exact preference rule. Expanded94 is partly
development-set. Pristine, unseen, additions, tilted, and new data
were never evaluated or used. Mandatory review retained, decline
0.6, single-observation bar DP. No em dashes.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CANDIDATES = ["v10", "Re1a35", "Re1a50", "Re2a35", "Re2a50",
              "Ee1a35", "Ee1a50", "Ee2a35", "Ee2a50"]


def main():
    train = json.load(open(os.path.join(HERE, "train-v12-info.json")))
    exp = json.load(open(os.path.join(
        HERE, "metrics-v12-expanded94.json")))
    expanded = {}
    for name in CANDIDATES:
        expanded[name] = {
            corner: exp["subsets"]["expanded94"]["models"][
                f"{name}_{corner}"]
            for corner in ("auto", "manual")}
    rows = {}
    for name in CANDIDATES:
        gen = train["synthetic_general"][name]
        close = train["synthetic_close_pooled"][name]
        ea, em = expanded[name]["auto"], expanded[name]["manual"]
        score = (0.35 * ea["macro_occupied_accuracy"]
                 + 0.25 * ea["macro_per_point"]
                 + 0.25 * close["auto_jitter"]["occupied_accuracy"]
                 + 0.15 * gen["auto_jitter"]["per_point_raw"])
        rows[name] = {
            "score": score,
            "synthetic_general": gen,
            "synthetic_close_pooled": close,
            "synthetic_close_by_family":
                train["synthetic_close_by_family"][name],
            "expanded94_auto_development_set": ea,
            "expanded94_manual_development_set": em,
        }
    v10 = rows["v10"]
    for name, row in rows.items():
        ea, em = (row["expanded94_auto_development_set"],
                  row["expanded94_manual_development_set"])
        gen = row["synthetic_general"]["auto_jitter"]
        gen10 = v10["synthetic_general"]["auto_jitter"]
        close = row["synthetic_close_pooled"]["auto_jitter"]
        close10 = v10["synthetic_close_pooled"]["auto_jitter"]
        guard = {
            "decline_100_and_confident_wrong_0":
                ea["decline_rate"] == 1.0 and em["decline_rate"] == 1.0
                and ea["confident_wrong"] == 0
                and em["confident_wrong"] == 0,
            "expanded_auto_exact_at_least_10": ea["exact_count"] >= 10,
            "expanded_auto_exact_at_least_11_preferred":
                ea["exact_count"] >= 11,
            "expanded_manual_exact_at_least_9": em["exact_count"] >= 9,
            "expanded_auto_empty_at_least_90.6":
                ea["empty_accuracy"] >= 0.906,
            "synthetic_general_jitter_pp_within_0.3":
                gen["per_point_raw"] >= gen10["per_point_raw"] - 0.003,
            "synthetic_general_jitter_empty_within_0.5":
                gen["empty_accuracy"] >= gen10["empty_accuracy"] - 0.005,
            "synthetic_general_jitter_raw_exact_within_3_boards":
                gen["raw_board_exact_count"]
                >= gen10["raw_board_exact_count"] - 3,
        }
        row["guardrails"] = guard
        row["guardrails_pass"] = all(
            v for k, v in guard.items()
            if k != "expanded_auto_exact_at_least_11_preferred")
        row["score_minus_v10"] = row["score"] - v10["score"]
        row["close_jitter_sign_flips_minus_v10"] = (
            close["sign_flips"] - close10["sign_flips"])
        row["adoptable_by_preregistration"] = bool(
            name != "v10" and row["guardrails_pass"]
            and row["score_minus_v10"] >= 0.003
            and row["close_jitter_sign_flips_minus_v10"] < 0)
    ranked = sorted((n for n in CANDIDATES if n != "v10"),
                    key=lambda n: rows[n]["score"], reverse=True)
    eligible = [n for n in ranked
                if rows[n]["adoptable_by_preregistration"]]
    preferred = [n for n in eligible
                 if rows[n]["expanded94_auto_development_set"]
                 ["exact_count"] >= 11]
    chosen_pool = preferred if preferred else eligible
    chosen = chosen_pool[0] if chosen_pool else None
    best = ranked[0]
    out = {
        "note": "Selection only on held-out synthetic plus expanded94 "
                "macro/LOSO; expanded94 partly development-set; "
                "pristine/unseen/additions/tilted/new never "
                "evaluated or used by this worker; honest cells not "
                "spent; mandatory review, "
                "decline 0.6, single-observation bar DP gamma 2.0",
        "preregistration": "PREREGISTRATION-v12.md",
        "exact_guardrail": "expanded94 auto exact at least 10/94 hard, at least 11/94 preferred by ranking restriction (development-set)",
        "score_formula": "0.35 expanded auto macro occupied + 0.25 "
                         "expanded auto macro per-point + 0.25 synthetic "
                         "close jitter occupied + 0.15 synthetic general "
                         "jitter per-point",
        "bar_head_sha256_arrays": train["bar_head_sha256_arrays"],
        "train_info": {k: train[k] for k in (
            "init", "themes", "positions", "boards", "test_boards",
            "close_boards_per_family", "train_height_hist",
            "test_height_hist", "train_render_seconds",
            "test_render_seconds", "wall_seconds", "candidates",
            "exact_protection")},
        "ranking_by_score": ranked,
        "eligible_adoptable": eligible,
        "eligible_at_least_11_exact": preferred,
        "best_candidate_by_score": best,
        "chosen_candidate": chosen,
        "recommendation": ("adopt " + chosen if chosen
                           else "reject all, keep v10"),
        "models": rows,
    }
    with open(os.path.join(HERE, "metrics-v12.json"), "w") as f:
        json.dump(out, f, indent=1)
    for name in ["v10"] + ranked:
        r = rows[name]
        ea = r["expanded94_auto_development_set"]
        em = r["expanded94_manual_development_set"]
        g = r["synthetic_general"]["auto_jitter"]
        c = r["synthetic_close_pooled"]["auto_jitter"]
        print(f"{name} score {r['score']:.4f} d {r['score_minus_v10']:+.4f} "
              f"guard {r['guardrails_pass']} adoptable "
              f"{r['adoptable_by_preregistration']} | exp auto "
              f"{ea['exact']} pp {100*ea['per_point']:.1f} occ "
              f"{100*ea['occupied_accuracy']:.1f} empty "
              f"{100*ea['empty_accuracy']:.1f} macro {100*ea['macro_per_point']:.1f}/"
              f"{100*ea['macro_occupied_accuracy']:.1f} loso "
              f"{100*ea['loso_macro_pp_min']:.1f}-{100*ea['loso_macro_pp_max']:.1f} "
              f"flips {ea['sign_flips']} | exp man {em['exact']} pp "
              f"{100*em['per_point']:.1f} occ {100*em['occupied_accuracy']:.1f} | "
              f"syn gen jit pp {100*g['per_point_raw']:.1f} occ "
              f"{100*g['occupied_accuracy']:.1f} empty "
              f"{100*g['empty_accuracy']:.1f} flips {g['sign_flips']} | "
              f"syn close jit pp {100*c['per_point_raw']:.1f} occ "
              f"{100*c['occupied_accuracy']:.1f} empty "
              f"{100*c['empty_accuracy']:.1f} flips {c['sign_flips']} "
              f"gen-exact {g['raw_board_exact_count']}/{g['boards']} "
              f"close-exact {c['raw_board_exact_count']}/{c['boards']} "
              f"corr {ea['mean_corrections']:.2f}")
    print("recommendation", out["recommendation"])


if __name__ == "__main__":
    main()
