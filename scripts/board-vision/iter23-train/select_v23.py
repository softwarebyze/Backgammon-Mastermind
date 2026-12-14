#!/usr/bin/env python3
"""Combine synthetic and expanded94 metrics, apply iter23 guardrails.

Expanded94 is a development-set. All221, pristine, and honest-check
sets were never evaluated or used. Mandatory review retained,
decline 0.6, bar DP gamma 2.0, bar margin tau 0.55, bar head
F2e2a275 frozen byte-equal. Synthetic is not real accuracy.
No em dashes.
"""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CANDIDATES = [f"{arm}e{e}a{a:02d}" for arm in ("P1", "P3")
              for e in (1, 2) for a in (5, 10, 20)]


def syn_conf_wrong(syn):
    total = 0
    for kind in ("general", "close_pooled", "targeted_pooled",
                 "hard17", "hard18", "midlum"):
        for variant in ("id", "auto_jitter"):
            total += syn[kind][variant]["confident_wrong"]
    return total


def syn_pooled_jitter(syn):
    """Pooled auto_jitter occupied/empty rates over selection sets."""
    occ_n = occ_empty = occ_correct = 0
    empty_n = empty_correct = empty_occ = 0
    for kind in ("general", "close_pooled", "targeted_pooled",
                 "hard17", "hard18", "midlum"):
        m = syn[kind]["auto_jitter"]
        occ_n += m["occupied_n"]
        occ_empty += m["occupied_to_empty"]
        occ_correct += m["occupied_accuracy"] * m["occupied_n"]
        empty_n += m["empty_n"]
        empty_correct += m["empty_accuracy"] * m["empty_n"]
        empty_occ += m["empty_to_occupied"]
    return {
        "occupied_n": occ_n,
        "occupied_to_empty": occ_empty,
        "occupied_to_empty_rate": occ_empty / occ_n,
        "occupied_accuracy": occ_correct / occ_n,
        "empty_n": empty_n,
        "empty_to_occupied": empty_occ,
        "empty_to_occupied_rate": empty_occ / empty_n,
        "empty_accuracy": empty_correct / empty_n,
    }


def file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    train = json.load(open(os.path.join(HERE, "train-v23-info.json")))
    exp = json.load(open(os.path.join(
        HERE, "metrics-v23-expanded94.json")))
    rows = {}
    for name in ["v14"] + CANDIDATES:
        ea = exp["subsets"]["expanded94"]["models"][f"{name}_auto"]
        em = exp["subsets"]["expanded94"]["models"][f"{name}_manual"]
        syn = train["synthetic"][name]
        score = (0.25 * ea["macro_occupied_accuracy"]
                 + 0.15 * ea["macro_per_point"]
                 + 0.20 * syn["hard_pooled"]["auto_jitter"]
                 ["occupied_accuracy"]
                 + 0.15 * syn["targeted_by_set"]["shadow"]
                 ["auto_jitter"]["occupied_accuracy"]
                 + 0.10 * syn["general"]["auto_jitter"]
                 ["per_point_raw"]
                 + 0.15 * syn["close_pooled"]["auto_jitter"]
                 ["occupied_accuracy"])
        model_file = None
        model_sha = None
        if name != "v14":
            model_file = f"model_v23_candidate{name}.npz"
            model_sha = file_sha256(os.path.join(HERE, model_file))
        rows[name] = {
            "score": score,
            "synthetic_confident_wrong_pooled": syn_conf_wrong(syn),
            "synthetic_pooled_jitter": syn_pooled_jitter(syn),
            "synthetic": syn,
            "expanded94_auto_development_set": ea,
            "expanded94_manual_development_set": em,
            "model_file": model_file,
            "model_file_sha256": model_sha,
        }
    base = rows["v14"]
    bea = base["expanded94_auto_development_set"]
    bsyn = base["synthetic"]

    def jit(row, kind):
        return row["synthetic"][kind]["auto_jitter"]

    for name, row in rows.items():
        ea, em = (row["expanded94_auto_development_set"],
                  row["expanded94_manual_development_set"])
        shadow = row["synthetic"]["targeted_by_set"]["shadow"][
            "auto_jitter"]
        bshadow = bsyn["targeted_by_set"]["shadow"]["auto_jitter"]
        guard = {
            "expanded_auto_exact_at_least_11_development_set":
                ea["exact_count"] >= 11,
            "expanded_manual_exact_at_least_10_development_set":
                em["exact_count"] >= 10,
            "decline_100_and_confident_wrong_0_expanded_development_set":
                ea["decline_rate"] == 1.0 and em["decline_rate"] == 1.0
                and ea["confident_wrong"] == 0
                and em["confident_wrong"] == 0,
            "synthetic_confident_wrong_pooled_at_most_v14":
                row["synthetic_confident_wrong_pooled"]
                <= base["synthetic_confident_wrong_pooled"],
            "macro_pp_and_occ_within_0.002_development_set":
                ea["macro_per_point"] >= bea["macro_per_point"] - 0.002
                and ea["macro_occupied_accuracy"]
                >= bea["macro_occupied_accuracy"] - 0.002,
            "expanded_auto_occupied_within_0.002_development_set":
                ea["occupied_accuracy"]
                >= bea["occupied_accuracy"] - 0.002,
            "expanded_auto_empty_at_least_90.6_development_set":
                ea["empty_accuracy"] >= 0.906,
            "synthetic_general_jitter_pp_within_0.003":
                jit(row, "general")["per_point_raw"]
                >= jit(base, "general")["per_point_raw"] - 0.003,
            "synthetic_shadow_jitter_occupied_within_0.005":
                shadow["occupied_accuracy"]
                >= bshadow["occupied_accuracy"] - 0.005,
            "synthetic_close_jitter_occupied_within_0.005":
                jit(row, "close_pooled")["occupied_accuracy"]
                >= jit(base, "close_pooled")["occupied_accuracy"]
                - 0.005,
            "synthetic_targeted_jitter_pp_within_0.003":
                jit(row, "targeted_pooled")["per_point_raw"]
                >= jit(base, "targeted_pooled")["per_point_raw"]
                - 0.003,
            "synthetic_hard_pooled_jitter_occupied_within_0.002":
                jit(row, "hard_pooled")["occupied_accuracy"]
                >= jit(base, "hard_pooled")["occupied_accuracy"]
                - 0.002,
            "synthetic_general_jitter_empty_within_0.005":
                jit(row, "general")["empty_accuracy"]
                >= jit(base, "general")["empty_accuracy"] - 0.005,
            "synthetic_general_jitter_exact_at_least_baseline_minus_3":
                jit(row, "general")["raw_board_exact_count"]
                >= jit(base, "general")["raw_board_exact_count"] - 3,
            "synthetic_close_jitter_exact_at_least_baseline_minus_2":
                jit(row, "close_pooled")["raw_board_exact_count"]
                >= jit(base, "close_pooled")["raw_board_exact_count"]
                - 2,
            "synthetic_shadow_jitter_exact_at_least_baseline_minus_2":
                shadow["raw_board_exact_count"]
                >= bshadow["raw_board_exact_count"] - 2,
            "synthetic_hard17_jitter_exact_at_least_baseline_minus_2":
                jit(row, "hard17")["raw_board_exact_count"]
                >= jit(base, "hard17")["raw_board_exact_count"] - 2,
            "synthetic_hard18_jitter_exact_at_least_baseline_minus_2":
                jit(row, "hard18")["raw_board_exact_count"]
                >= jit(base, "hard18")["raw_board_exact_count"] - 2,
            "synthetic_pooled_jitter_occupied_to_empty_rate_below_v14":
                row["synthetic_pooled_jitter"]
                ["occupied_to_empty_rate"]
                < base["synthetic_pooled_jitter"]
                ["occupied_to_empty_rate"],
            "synthetic_pooled_jitter_empty_within_0.005":
                row["synthetic_pooled_jitter"]["empty_accuracy"]
                >= base["synthetic_pooled_jitter"]["empty_accuracy"]
                - 0.005,
            "synthetic_pooled_jitter_occupied_within_0.002":
                row["synthetic_pooled_jitter"]["occupied_accuracy"]
                >= base["synthetic_pooled_jitter"]
                ["occupied_accuracy"] - 0.002,
            "bar_head_byte_equal_F2e2a275": (
                True if name == "v14" else
                train["arms"][name[:2]]["snapshots"][name]
                ["bar_head_byte_equal_F2e2a275"]
                and train["arms"][name[:2]]["snapshots"][name]
                ["bar_head_sha256_arrays"]
                == train["bar_head_sha256_arrays"]),
        }
        row["guardrails"] = guard
        row["guardrails_pass"] = all(guard.values())
        row["failed_guardrails"] = [k for k, v in guard.items()
                                    if not v]
        row["score_minus_v14"] = row["score"] - base["score"]
        row["adoptable_by_preregistration"] = bool(
            name != "v14" and row["guardrails_pass"]
            and row["score_minus_v14"] >= 0.0015)
    ranked = sorted(CANDIDATES, key=lambda n: rows[n]["score"],
                    reverse=True)
    eligible = [n for n in ranked
                if rows[n]["adoptable_by_preregistration"]]
    chosen = eligible[0] if eligible else None
    out = {
        "note": "Selection only on fresh-seed held-out synthetic "
                "plus expanded94 macro/LOSO development-set; "
                "all221, pristine, and honest-check sets never "
                "evaluated or used by this worker; mandatory "
                "review, decline 0.6, bar DP gamma 2.0, tau 0.55, "
                "bar head F2e2a275 frozen byte-equal; synthetic "
                "is not real accuracy; expanded94 is "
                "development-set",
        "preregistration": "PREREGISTRATION-iter23-train.md",
        "baseline": "v14 point head G36e1a10 plus bar head "
                    "F2e2a275 plus bar DP gamma 2.0 plus tau 0.55",
        "score_formula": "0.25 expanded94 auto macro occupied "
                         "(development-set) + 0.15 expanded94 auto "
                         "macro per-point (development-set) + 0.20 "
                         "synthetic hard pooled jitter occupied + "
                         "0.15 synthetic shadow jitter occupied + "
                         "0.10 synthetic general jitter per-point + "
                         "0.15 synthetic close jitter occupied",
        "bar_head_sha256_arrays": train["bar_head_sha256_arrays"],
        "train_info": {k: train[k] for k in (
            "init", "selection_seeds", "workers", "boards",
            "chunk_boards", "test_boards",
            "close_boards_per_family", "targeted_boards",
            "train_render_seconds", "test_render_seconds",
            "wall_seconds", "arms", "penalty", "hard_chunk_theme_counts",
            "midlum_selection_theme_meta")},
        "ranking_by_score": ranked,
        "eligible_adoptable": eligible,
        "best_candidate_by_score": ranked[0],
        "chosen_candidate": chosen,
        "recommendation": (
            "FLAG FOR COORDINATOR: candidate " + chosen
            + " passes all guardrails and score threshold; "
            "not adopted by this worker, no honest cell spent; "
            "coordinator decides honest check" if chosen
            else "reject all, keep v14, no honest cell spent"),
        "models": rows,
    }
    with open(os.path.join(HERE, "metrics-train-iter23.json"),
              "w") as fh:
        json.dump(out, fh, indent=1)
    for name in ["v14"] + ranked:
        r = rows[name]
        ea = r["expanded94_auto_development_set"]
        em = r["expanded94_manual_development_set"]
        syn = r["synthetic"]
        g = syn["general"]["auto_jitter"]
        c = syn["close_pooled"]["auto_jitter"]
        sh = syn["targeted_by_set"]["shadow"]["auto_jitter"]
        hp = syn["hard_pooled"]["auto_jitter"]
        mi = syn["midlum"]["auto_jitter"]
        print(f"{name} score {r['score']:.4f} "
              f"d {r['score_minus_v14']:+.4f} "
              f"guard {r['guardrails_pass']} adoptable "
              f"{r['adoptable_by_preregistration']} "
              f"failed {r['failed_guardrails']} | exp auto "
              f"{ea['exact']} pp {100*ea['per_point']:.1f} occ "
              f"{100*ea['occupied_accuracy']:.1f} empty "
              f"{100*ea['empty_accuracy']:.1f} macro "
              f"{100*ea['macro_per_point']:.1f}/"
              f"{100*ea['macro_occupied_accuracy']:.1f} "
              f"development-set | exp man {em['exact']} "
              f"development-set | syn gen jit pp "
              f"{100*g['per_point_raw']:.1f} occ "
              f"{100*g['occupied_accuracy']:.1f} exact "
              f"{g['raw_board_exact_count']}/{g['boards']} | "
              f"close occ {100*c['occupied_accuracy']:.1f} exact "
              f"{c['raw_board_exact_count']}/{c['boards']} | "
              f"shadow occ {100*sh['occupied_accuracy']:.1f} | "
              f"hard pooled occ {100*hp['occupied_accuracy']:.1f} | "
              f"midlum occ {100*mi['occupied_accuracy']:.1f} pos "
              f"{100*mi['positive_occupied_accuracy']:.1f} neg "
              f"{100*mi['negative_occupied_accuracy']:.1f} exact "
              f"{mi['raw_board_exact_count']}/{mi['boards']} | "
              f"syn conf-wrong {r['synthetic_confident_wrong_pooled']} "
              f"| borne-off "
              f"{syn['borne_off']['mean_predicted_borne_off_true_zero']:.3f}")
    print("recommendation", out["recommendation"])


if __name__ == "__main__":
    main()
