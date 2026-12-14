#!/usr/bin/env python3
"""Iteration 13 bar worker: calibration / bar decline threshold sweep.

Implements PREREGISTRATION.md exactly. Selection data only: iter12
synthetic selection cache (seed0 1210900), iter12 synthetic
confirmation cache (seed0 1211900, used for selection this iteration
per task, flagged), expanded94 macro/LOSO (development-set).
Pristine, unseen, additions, all196 never touched. Point head frozen.
Mandatory review retained. No em dashes.

Levers: bar margin decline threshold tau, bar temperature T_extra,
DP bar_pair_gamma interaction, alpha fallback only if A and B fail.
"""
import json
import os
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
ITER12 = os.path.join(ROOT, "iter12-bar")
sys.path.insert(0, ITER12)
import bar_common as B  # noqa: E402  (read-only reuse of iter12 code)

TAUS = [round(0.05 * i, 2) for i in range(19)]          # 0.00 .. 0.90
T_EXTRAS = [1.0, 1.1, 1.2, 1.35, 1.5, 1.75, 2.0]
GAMMAS = [1.0, 2.0, 3.0, 4.0]
MODELS = {
    "F2e2a275": os.path.join(ITER12, "model_bar_F2e2a275.npz"),
    "F2e2a20": os.path.join(ITER12, "model_bar_F2e2a20.npz"),
    "F2e2a35": os.path.join(ITER12, "model_bar_F2e2a35.npz"),
}


def load_bar_params(path):
    with np.load(path) as z:
        return {k: z["bar_" + k].astype(np.float32)
                for k in B.I.PARAM_KEYS}


def load_synth(cache_name):
    z = np.load(os.path.join(ITER12, cache_name))
    return {
        "point_probs24": z["point_probs24"].astype(np.float64),
        "bar_feats": z["bar_feats"],
        "truth": z["labels"].astype(np.int64),
        "variant": np.array([str(v) for v in z["variant"]]),
        "signs": None, "sources": None,
    }


def prepare(datasets, bar_params):
    """Attach raw q, point DP cache (tau/T/gamma independent)."""
    for ds in datasets.values():
        ds["q_raw"] = B.bar_q(bar_params, ds["bar_feats"])
        probs = B.assemble_probs(ds["point_probs24"], ds["q_raw"],
                                 ds["signs"])
        ds["point_cache"] = B.point_dp(np.log(np.maximum(probs, 1e-12)))
    return datasets


def temper_q(q_label, t_extra):
    if t_extra == 1.0:
        return q_label
    q = np.maximum(q_label, 1e-12) ** (1.0 / t_extra)
    return q / q.sum(axis=1, keepdims=True)


def decode_setting(ds, t_extra, gamma):
    """Return pred, chosen-min conf, bar margin, tempered q."""
    probs = B.assemble_probs(ds["point_probs24"], ds["q_raw"],
                             ds["signs"])
    q = temper_q(probs[:, 24].copy(), t_extra)
    probs[:, 24] = q
    probs[:, 25] = q
    cfg = dict(B.BASE_CONFIG, bar_pair_gamma=gamma)
    pred = B.decode_batch(probs, cfg, point_cache=ds["point_cache"])
    n = len(pred)
    chosen = np.stack([probs[i, np.arange(26), pred[i, :26] + 8]
                       for i in range(n)])
    top2 = np.partition(q, -2, axis=1)[:, -2:]
    margin = top2.max(axis=1) - top2.min(axis=1)
    return pred, chosen.min(axis=1), margin, q


def board_metrics(pred, truth, chosen_min, margin, tau, mask=None):
    if mask is not None:
        pred, truth = pred[mask], truth[mask]
        chosen_min, margin = chosen_min[mask], margin[mask]
    n = len(truth)
    wrong26 = pred[:, :26] != truth[:, :26]
    exact = ~wrong26.any(axis=1)
    nz = truth[:, 24:26] != 0
    decline = (chosen_min < 0.6) | (margin < tau)
    return {
        "n": int(n),
        "exact_count": int(exact.sum()),
        "exact": f"{int(exact.sum())}/{n}",
        "mean_corrections": float(wrong26.sum(axis=1).mean()),
        "bar_nonzero_correct": int(
            (nz & (pred[:, 24:26] == truth[:, 24:26])).sum()),
        "bar_nonzero_n": int(nz.sum()),
        "bar_nonzero": (f"{int((nz & (pred[:, 24:26] == truth[:, 24:26])).sum())}"
                        f"/{int(nz.sum())}"),
        "bar_nonzero_recall": float(
            (nz & (pred[:, 24:26] == truth[:, 24:26])).sum()
            / max(nz.sum(), 1)),
        "bar_empty_fp": int(((~nz) & (pred[:, 24:26] != 0)).sum()),
        "bar_empty_n": int((~nz).sum()),
        "decline_rate": float(decline.mean()),
        "declined_count": int(decline.sum()),
        "confident_wrong": int(((~decline) & ~exact).sum()),
        "accepted_exact": int(((~decline) & exact).sum()),
        "accepted_count": int((~decline).sum()),
        "bar_flag_rate": float((margin < tau).mean()) if tau > 0 else 0.0,
        "bar_flag_count": int((margin < tau).sum()) if tau > 0 else 0,
    }


def evaluate(datasets, t_extra, gamma, tau):
    """Full metrics for one setting across all selection datasets."""
    out = {}
    for name, ds in datasets.items():
        pred, chosen_min, margin, q = decode_setting(ds, t_extra, gamma)
        m = board_metrics(pred, ds["truth"], chosen_min, margin, tau)
        if ds["variant"] is not None:
            for vname in ("id", "auto_jitter"):
                m[vname] = board_metrics(
                    pred, ds["truth"], chosen_min, margin, tau,
                    mask=ds["variant"] == vname)
        if ds["sources"] is not None:
            # macro / LOSO from iter12 code (tau independent parts)
            probs = B.assemble_probs(ds["point_probs24"], ds["q_raw"],
                                     ds["signs"])
            full = B.metrics(pred, ds["truth"], probs, ds["sources"])
            for k in ("macro_bar_strip_accuracy", "macro_corrections",
                      "macro_per_point", "macro_exact_rate",
                      "loso_bar_nonzero_recall_range",
                      "loso_bar_empty_fp_range",
                      "loso_corrections_range", "bar_strip_accuracy",
                      "bar_signed_accuracy", "per_point"):
                m[k] = full[k]
            m["note"] = "expanded94 partly development-set"
        out[name] = m
    return out


def check_criteria(res, ref):
    """Preregistered success criteria. Returns (ok, failures)."""
    f = []
    sel, conf = res["synth_sel"], res["synth_conf"]
    rsel, rconf = ref["synth_sel"], ref["synth_conf"]
    if sel["confident_wrong"] > 2:
        f.append(f"sel confident_wrong {sel['confident_wrong']} > 2")
    if conf["confident_wrong"] > 1:
        f.append(f"conf confident_wrong {conf['confident_wrong']} > 1")
    for nm, c, r in (("sel", sel, rsel), ("conf", conf, rconf)):
        if r["exact_count"] - c["exact_count"] > 7:
            f.append(f"{nm} exact drop {r['exact_count'] - c['exact_count']} > 7")
        if r["bar_nonzero_recall"] - c["bar_nonzero_recall"] > 0.01:
            f.append(f"{nm} nonzero recall drop over 1.0 point")
        if c["bar_empty_fp"] > r["bar_empty_fp"]:
            f.append(f"{nm} empty FP {c['bar_empty_fp']} above F2 {r['bar_empty_fp']}")
    if sel["accepted_exact"] < 2:
        f.append(f"sel accepted_exact {sel['accepted_exact']} < 2")
    if conf["accepted_exact"] < 7:
        f.append(f"conf accepted_exact {conf['accepted_exact']} < 7")
    for corner in ("exp_auto", "exp_manual"):
        c, r = res[corner], ref[corner]
        if c["bar_empty_fp"] != 0:
            f.append(f"{corner} FP {c['bar_empty_fp']} != 0 (dev)")
        floor = 10 if corner == "exp_auto" else 8
        if c["bar_nonzero_correct"] < floor:
            f.append(f"{corner} nonzero {c['bar_nonzero_correct']} < {floor} (dev)")
        if c["exact_count"] < 10:
            f.append(f"{corner} exact {c['exact_count']} < 10 (dev)")
        if r["macro_bar_strip_accuracy"] - c["macro_bar_strip_accuracy"] > 0.005:
            f.append(f"{corner} macro bar strip drop over 0.5pt (dev)")
        if (c["loso_bar_nonzero_recall_range"][0]
                < r["loso_bar_nonzero_recall_range"][0] - 1e-12):
            f.append(f"{corner} LOSO nonzero recall lower bound down (dev)")
    return (not f), f


def sweep_grid(datasets, ref, gamma=2.0):
    rows = []
    for t in T_EXTRAS:
        for tau in TAUS:
            res = evaluate(datasets, t, gamma, tau)
            ok, fails = check_criteria(res, ref)
            rows.append({"t_extra": t, "tau": tau, "gamma": gamma,
                         "pass": ok, "failures": fails, "metrics": res})
    return rows


def select(rows):
    """Minimal intervention lexicographic with CW buffer target."""
    passing = [r for r in rows if r["pass"]]
    if not passing:
        return None
    t_best = min(r["t_extra"] for r in passing)
    cand = [r for r in passing if r["t_extra"] == t_best]
    buffer = [r for r in cand
              if r["metrics"]["synth_sel"]["confident_wrong"] <= 1
              and r["metrics"]["synth_conf"]["confident_wrong"] <= 0]
    pool = buffer if buffer else cand
    chosen = min(pool, key=lambda r: r["tau"])
    chosen = dict(chosen)
    chosen["buffer_target_met"] = bool(buffer)
    return chosen


def brief_row(r):
    s, c = r["metrics"]["synth_sel"], r["metrics"]["synth_conf"]
    a, m = r["metrics"]["exp_auto"], r["metrics"]["exp_manual"]
    return (f"T={r['t_extra']:.2f} tau={r['tau']:.2f} g={r['gamma']:.0f} "
            f"{'PASS' if r['pass'] else 'fail'} | "
            f"sel CW {s['confident_wrong']} exact {s['exact']} "
            f"nz {s['bar_nonzero']} FP {s['bar_empty_fp']} "
            f"decl {100*s['decline_rate']:.2f}% accExact {s['accepted_exact']} | "
            f"conf CW {c['confident_wrong']} exact {c['exact']} "
            f"nz {c['bar_nonzero']} FP {c['bar_empty_fp']} "
            f"decl {100*c['decline_rate']:.2f}% accExact {c['accepted_exact']} | "
            f"expAuto(dev) exact {a['exact']} nz {a['bar_nonzero']} "
            f"FP {a['bar_empty_fp']} barFlag {a['bar_flag_count']}/94 | "
            f"expMan(dev) exact {m['exact']} nz {m['bar_nonzero']} "
            f"FP {m['bar_empty_fp']} barFlag {m['bar_flag_count']}/94")


def main():
    expanded = B.expanded94()  # read-only iter11 cache, development-set
    base_datasets = {
        "synth_sel": load_synth("synthetic-selection-cache.npz"),
        "synth_conf": load_synth("synthetic-confirm-cache.npz"),
        "exp_auto": {"point_probs24": expanded["auto"]["point_probs24"].astype(np.float64),
                     "bar_feats": expanded["auto"]["bar_feats"],
                     "truth": expanded["auto"]["truth"],
                     "variant": None, "signs": expanded["auto"]["signs"],
                     "sources": expanded["auto"]["sources"]},
        "exp_manual": {"point_probs24": expanded["manual"]["point_probs24"].astype(np.float64),
                       "bar_feats": expanded["manual"]["bar_feats"],
                       "truth": expanded["manual"]["truth"],
                       "variant": None, "signs": expanded["manual"]["signs"],
                       "sources": expanded["manual"]["sources"]},
    }

    # Reference: F2e2a275 current setting, must reproduce iter12.
    datasets = prepare({k: dict(v) for k, v in base_datasets.items()},
                       load_bar_params(MODELS["F2e2a275"]))
    ref = evaluate(datasets, 1.0, 2.0, 0.0)
    print("REF F2e2a275 tau0 T1 g2:", brief_row(
        {"t_extra": 1.0, "tau": 0.0, "gamma": 2.0, "pass": False,
         "metrics": ref}), flush=True)
    expect = {
        "synth_sel": dict(exact_count=434, bar_nonzero_correct=539,
                          bar_empty_fp=41, confident_wrong=5),
        "synth_conf": dict(exact_count=453, bar_nonzero_correct=531,
                           bar_empty_fp=53, confident_wrong=4),
        "exp_auto": dict(exact_count=11, bar_nonzero_correct=10,
                         bar_empty_fp=0, confident_wrong=0),
        "exp_manual": dict(exact_count=11, bar_nonzero_correct=8,
                           bar_empty_fp=0, confident_wrong=0),
    }
    for ds_name, exp in expect.items():
        for k, v in exp.items():
            assert ref[ds_name][k] == v, (ds_name, k, ref[ds_name][k], v)
    print("reproduction vs iter12: OK", flush=True)

    # v10 baseline reference (context only, not selection).
    _, _, v10_bar = B.load_v10()
    v10_ds = prepare({k: dict(v) for k, v in base_datasets.items()},
                     v10_bar)
    v10_ref = evaluate(v10_ds, 1.0, 2.0, 0.0)
    print("REF v10 tau0 T1 g2:", brief_row(
        {"t_extra": 1.0, "tau": 0.0, "gamma": 2.0, "pass": False,
         "metrics": v10_ref}), flush=True)

    # Diagnostics: F2 confident-wrong boards on synthetic caches.
    diagnostics = {}
    for name in ("synth_sel", "synth_conf"):
        ds = datasets[name]
        pred, chosen_min, margin, q = decode_setting(ds, 1.0, 2.0)
        exact = ~(pred[:, :26] != ds["truth"][:, :26]).any(axis=1)
        cw = np.where((chosen_min >= 0.6) & ~exact)[0]
        acc_exact = np.where((chosen_min >= 0.6) & exact)[0]
        diagnostics[name] = {
            "confident_wrong_boards": [
                {"row": int(i), "variant": str(ds["variant"][i]),
                 "bar_margin": float(margin[i]),
                 "bar_top1": float(q[i].max()),
                 "bar_argmax_signed": int(q[i].argmax() - 8),
                 "chosen_min_conf": float(chosen_min[i]),
                 "pred_bar": [int(pred[i, 24]), int(pred[i, 25])],
                 "truth_bar": [int(ds["truth"][i, 24]),
                               int(ds["truth"][i, 25])],
                 "point_errors": int(
                     (pred[i, :24] != ds["truth"][i, :24]).sum()),
                 "bar_errors": int(
                     (pred[i, 24:26] != ds["truth"][i, 24:26]).sum())}
                for i in cw],
            "accepted_exact_margins": sorted(
                float(margin[i]) for i in acc_exact),
            "accepted_margins_all": sorted(
                float(margin[i]) for i in np.where(chosen_min >= 0.6)[0]),
        }
        print(name, "CW margins",
              [round(float(margin[i]), 3) for i in cw],
              "accepted-exact margins",
              [round(float(m), 3)
               for m in diagnostics[name]["accepted_exact_margins"]],
              flush=True)

    # Stage A grid.
    rows_a = sweep_grid(datasets, ref, gamma=2.0)
    for r in rows_a:
        if r["tau"] in (0.0, 0.2, 0.4, 0.6, 0.8) or r["pass"]:
            print("A", brief_row(r), flush=True)
    chosen = select(rows_a)
    stage = "A" if chosen else None

    # Stage B gamma interaction.
    rows_b = []
    settings_b = [(1.0, 0.0)]
    if chosen:
        settings_b.append((chosen["t_extra"], chosen["tau"]))
    temp_only = [r for r in rows_a if r["tau"] == 0.0]
    best_temp = min(temp_only, key=lambda r: (
        r["metrics"]["synth_sel"]["confident_wrong"]
        + r["metrics"]["synth_conf"]["confident_wrong"],
        r["t_extra"]))
    settings_b.append((best_temp["t_extra"], 0.0))
    seen = set()
    for t, tau in settings_b:
        if (t, tau) in seen:
            continue
        seen.add((t, tau))
        for g in GAMMAS:
            res = evaluate(datasets, t, g, tau)
            ok, fails = check_criteria(res, ref)
            row = {"t_extra": t, "tau": tau, "gamma": g, "pass": ok,
                   "failures": fails, "metrics": res}
            rows_b.append(row)
            print("B", brief_row(row), flush=True)
    if chosen is None:
        passing_b = [r for r in rows_b if r["pass"]]
        if passing_b:
            chosen = min(passing_b,
                         key=lambda r: (r["t_extra"], r["tau"],
                                        abs(r["gamma"] - 2.0)))
            chosen = dict(chosen, buffer_target_met=False)
            stage = "B"

    # Stage C alpha fallback, only if A and B failed.
    rows_c = {}
    if chosen is None:
        for model in ("F2e2a20", "F2e2a35"):
            ds_c = prepare({k: dict(v) for k, v in base_datasets.items()},
                           load_bar_params(MODELS[model]))
            rows_c[model] = sweep_grid(ds_c, ref, gamma=2.0)
            for r in rows_c[model]:
                if r["pass"]:
                    print("C", model, brief_row(r), flush=True)
            cand = select(rows_c[model])
            if cand and chosen is None:
                chosen = dict(cand, model=model)
                stage = "C"

    out = {
        "note": ("Iteration 13 bar calibration/decline sweep. "
                 "Expanded94 partly development-set, flagged dev. "
                 "Synthetic confirmation cache used for selection "
                 "this iteration per task, so not untouched. "
                 "Pristine/unseen/additions/all196 never evaluated. "
                 "Point head frozen. Mandatory review retained. "
                 "Synthetic is not real-photo accuracy."),
        "reference_F2e2a275": ref,
        "reference_v10_context_only": v10_ref,
        "diagnostics_F2_confident_wrong": diagnostics,
        "stage_A_grid": rows_a,
        "stage_B_gamma": rows_b,
        "stage_C_alpha_fallback": rows_c,
        "chosen_stage": stage,
        "chosen": ({"model": chosen.get("model", "F2e2a275"),
                    "t_extra": chosen["t_extra"], "tau": chosen["tau"],
                    "gamma": chosen["gamma"],
                    "buffer_target_met": chosen.get("buffer_target_met"),
                    "metrics": chosen["metrics"]}
                   if chosen else None),
        "verdict": "adopt" if chosen else "reject",
    }
    with open(os.path.join(HERE, "metrics-bar-iter13.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print("VERDICT", out["verdict"], "stage", stage)
    if chosen:
        print("CHOSEN", brief_row(chosen))
    else:
        # closest: fewest failures, then lowest CW sum
        allrows = rows_a + rows_b
        allrows.sort(key=lambda r: (
            len(r["failures"]),
            r["metrics"]["synth_sel"]["confident_wrong"]
            + r["metrics"]["synth_conf"]["confident_wrong"]))
        for r in allrows[:5]:
            print("CLOSEST", brief_row(r), r["failures"])


if __name__ == "__main__":
    main()
