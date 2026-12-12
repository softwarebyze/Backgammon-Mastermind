#!/usr/bin/env python3
"""Frozen-temperature transfer check for v9 (iter10 worker 5).

Temperatures are the expanded94 LOSO medians from eval_flags_iter10.py
(auto 0.82, manual 0.76). Applied frozen to every subset using the
saved per-frame probs_label (at shipped T=1.12; p_T propto
p_ship^(1.12/T)). Uniform temperature does not change totals-DP decode,
only chosen probabilities, so exact/wrong per board are unchanged;
what moves is decline acceptance, ECE, and NLL. Report-only on
unseen31/additions18/pristine14. No em dashes.
"""
import json, os
import numpy as np

ROOT = os.path.expanduser("~/workspace/board-vision-sim-loop")
HERE = os.path.join(ROOT, "iter10-flags")
EXPANDED = {"PPu38oxZNaE","cKO7bBCb7II","rACn3XKLOMM","6KkgZf582ro","a-NjHUOIo8w",
            "41aNoSehfZw","Ow_-WNcpLKo","d6rmNTK5zH8","b8Ncyz-tht0","DZvi938AG-k",
            "7KmvYPa0kus","spW1KHxS2lU","5iOq4qCi-mM","wikimedia-commons"}
UNSEEN = {"n4vUXc_UE6k","QpmQhMLfMMA","GmqfY2a1qjU","bPJNa7LZCIc",
          "Fk3RNL2RxSg","xzKW7xLlExE","VQWSsSpcGhs","zndiQmd15B8"}
PRISTINE9 = {"XiqTdC_CG4M","oM9nZr1YBNg","VX8xf8BKN-w","qmzJObOuKb4"}
def subset_of(s):
    if s in EXPANDED: return "expanded94"
    if s in UNSEEN: return "unseen31"
    if s in PRISTINE9: return "pristine14"
    return "additions18"

def rescale(probs, T):
    q = np.maximum(probs, 1e-12) ** (1.12 / T)
    return q / q.sum(2, keepdims=True)

out = {"note": "frozen expanded94 LOSO median temperatures applied report-only; decode unchanged by uniform temperature",
       "modes": {}}
for mode, T_new in (("auto", 0.82), ("manual", 0.76)):
    rows = [json.loads(l) for l in open(os.path.join(HERE, f"per-frame-v9-{mode}-157-flags.jsonl"))]
    groups = {}
    for r in rows:
        groups.setdefault(subset_of(r["source_id"]), []).append(r)
        groups.setdefault("all157", []).append(r)
        if r["source_id"] in PRISTINE9 and r["source_id"] != "qmzJObOuKb4":
            groups.setdefault("pristine12_excl_africa", []).append(r)
    out["modes"][mode] = {"frozen_T": T_new, "subsets": {}}
    for name, rs in sorted(groups.items()):
        probs = np.array([r["probs_label"][:26] for r in rs], dtype=np.float64)
        pred = np.array([r["pred"][:26] for r in rs]); truth = np.array([r["truth"][:26] for r in rs])
        exact = ~(pred != truth).any(1)
        entry = {"boards": len(rs), "exact": f"{int(exact.sum())}/{len(rs)}",
                 "bar_chosen_prob_max": float(np.array([r["chosen_prob"][24:26] for r in rs]).max())}
        for label, T in (("shipped_T1.12", 1.12), (f"frozen_T{T_new}", T_new)):
            p = rescale(probs, T)
            chosen = np.take_along_axis(p, np.clip(pred + 8, 0, 16)[:, :, None], 2)[:, :, 0]
            minconf = chosen.min(1)
            tidx = np.clip(truth + 8, 0, 16)
            p_truth = np.take_along_axis(p, tidx[:, :, None], 2)[:, :, 0]
            pf, correct = chosen.ravel(), (pred == truth).ravel()
            ece = 0.0
            for lo in np.arange(0, 1.0, 0.1):
                m = (pf >= lo) & (pf < lo + 0.1 + (1e-9 if lo > 0.85 else 0))
                if m.sum():
                    ece += m.sum() * abs(pf[m].mean() - correct[m].mean())
            entry[label] = {
                "decline_rate_at_0.6": float((minconf < 0.6).mean()),
                "accepted_at_0.6": int((minconf >= 0.6).sum()),
                "accepted_wrong_at_0.6": int(((minconf >= 0.6) & ~exact).sum()),
                "max_min_chosen_prob": float(minconf.max()),
                "chosen_prob_ece": float(ece / len(pf)),
                "truth_nll": float(-np.log(np.maximum(p_truth, 1e-12)).mean()),
                "sum_1_minus_p_per_board": float((1 - chosen).sum(1).mean()),
                "wrong_strips_per_board": float((pred != truth).sum(1).mean())}
        out["modes"][mode]["subsets"][name] = entry
        a, b = entry["shipped_T1.12"], entry[f"frozen_T{T_new}"]
        print(f"{mode:6s} {name:24s} n={len(rs):3d} exact {entry['exact']:7s} barPmax {entry['bar_chosen_prob_max']:.3f} | "
              f"T1.12 decline {a['decline_rate_at_0.6']:.3f} ECE {a['chosen_prob_ece']:.3f} NLL {a['truth_nll']:.3f} | "
              f"T{T_new} decline {b['decline_rate_at_0.6']:.3f} acc {b['accepted_at_0.6']} accWrong {b['accepted_wrong_at_0.6']} "
              f"maxMin {b['max_min_chosen_prob']:.3f} ECE {b['chosen_prob_ece']:.3f} NLL {b['truth_nll']:.3f} "
              f"sum1-p {b['sum_1_minus_p_per_board']:.2f} vs wrong {b['wrong_strips_per_board']:.2f}")
json.dump(out, open(os.path.join(HERE, "metrics-temperature-transfer-iter10.json"), "w"), indent=1)
print("wrote metrics-temperature-transfer-iter10.json")
