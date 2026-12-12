#!/usr/bin/env python3
"""Iteration 16 flags: re-derive flag thresholds for candidate v14 point G36e1a10 plus bar F2e2a275 plus bar DP plus bar margin tau 0.55.

Protocol (iter7/iter10, unchanged): LOSO on expanded94 only (94 frames,
14 sources, development set), separately per corner mode. Priority
maximizes strip F1 for catching wrong strips (flag chosen_prob < t);
needs-check maximizes precision subject to recall >= 0.90. Candidates
are unique chosen_prob values; final threshold is the median of LOSO
fold thresholds rounded to two decimals.

Chosen scores are regenerated with candidate inference at shipped T=1.12
(v14 point G36e1a10 with bar F2e2a275 frozen in the same npz) and the bar DP
candidate (single signed observation, bar_pair_gamma 2.0), using the
iter11-combined corner maps plus iter12 pristine25 auto corners.
Regeneration is asserted against iter14-combined
per-frame-v14-bardp-{auto,manual}-221.jsonl pred/truth/bar_margin on all
221 frames in both modes. Rows are restricted to the exact all221 frame
keys from that file before inference, so pristine38 and any iter14,
iter15, or iter16 sources are excluded and never scored or used for tuning.
The iter14-combined per-frame files carry no chosen_prob, so scores are
regenerated here and asserted against them. Frozen
thresholds are then applied check-only to unseen31, additions18,
pristine14, pristine13, pristine22, tilted4, pristine25 (already
evaluated once in iter13, check-only here, not pristine), all196 and
all221 honest subsets; none of those influenced any threshold,
temperature, tau, decline, or model choice. Tau 0.55 and decline 0.6
are checked, not re-tuned, on those cells. Strips 0 to 25 (24 points
plus 2 bar); tray excluded. Mandatory review retained; flags order
attention only, unflagged never means verified. No em dashes.
"""
import importlib.util, json, os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("OMP_NUM_THREADS", "2")
import numpy as np

ROOT = os.path.expanduser("~/workspace/board-vision-sim-loop")
HERE = os.path.join(ROOT, "iter16-flags")

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path)); spec.loader.exec_module(mod)
    return mod

ev = load("eval_v9", os.path.join(ROOT, "iter9-train", "eval_v9.py"))
harness = ev.harness
bar = load("bar_dp", os.path.join(ROOT, "iter10-bar", "bar_dp.py"))
LABELS = os.path.expanduser(
    "~/workspace/goals/backgammon-mastermind-board-scanner/hidden_files/real-eval-labels.jsonl")
rows_all = harness.load_labels(LABELS)
PRISTINE25 = {"3ghuL-KgeJY", "OT5imaZYvG8", "R5xksjxx0GY", "T-_1xpVOXms", "VjDNadO2Xgk"}
# Restrict to exact all221 keys scored in iter14-combined. This excludes
# pristine38 and any iter14/15/16 sources before inference, by construction.
ALL221_KEYS = set()
for _mode in ("auto", "manual"):
    _keys = set()
    for _line in open(os.path.join(ROOT, "iter14-combined", f"per-frame-v14-bardp-{_mode}-221.jsonl")):
        _d = json.loads(_line); _keys.add((_d["source_id"], _d["frame"]))
    assert len(_keys) == 221
    if ALL221_KEYS: assert _keys == ALL221_KEYS
    ALL221_KEYS = _keys
rows = [r for r in rows_all if (r["source_id"], os.path.basename(r["frame_path"])) in ALL221_KEYS]
assert len(rows) == 221, (len(rows_all), len(rows))
print(f"labels rows {len(rows_all)}, restricted to all221 keys {len(rows)}; pristine38/iter14/15/16 sources excluded before inference")
PRISTINE9 = {"XiqTdC_CG4M", "oM9nZr1YBNg", "VX8xf8BKN-w", "qmzJObOuKb4"}
PRISTINE10 = {"XQmuMnjjR90", "ZkEgDExAYUs", "qqtPfwSsb0c", "iNxNg_PUlDU"}
PRISTINE11 = {"tFaiykSfdDc", "u5WTdp-ocs8", "lfNwFaHHJJA", "VXyb8EFtPTQ", "d9osKFbHtVA"}
TILTED11 = {"wiki-293614687", "wiki-001", "wiki-49543113023", "wiki-board-jpg"}
subsets = {
    "expanded94": [r for r in rows if r["source_id"] in ev.EXPANDED_SOURCES],
    "unseen31": [r for r in rows if r["source_id"] in ev.UNSEEN_SOURCES],
    "additions18": [r for r in rows if r["source_id"] not in ev.KNOWN_SOURCES
                    and r["source_id"] not in PRISTINE9 and r["source_id"] not in PRISTINE10
                    and r["source_id"] not in PRISTINE11 and r["source_id"] not in TILTED11
                    and r["source_id"] not in PRISTINE25],
    "pristine14": [r for r in rows if r["source_id"] in PRISTINE9],
    "pristine13": [r for r in rows if r["source_id"] in PRISTINE10],
    "pristine22": [r for r in rows if r["source_id"] in PRISTINE11],
    "tilted4": [r for r in rows if r["source_id"] in TILTED11],
    "pristine25": [r for r in rows if r["source_id"] in PRISTINE25],
    "all196": [r for r in rows if r["source_id"] not in PRISTINE25],
    "all221": rows,
}
assert [len(subsets[k]) for k in ("expanded94", "unseen31", "additions18", "pristine14",
        "pristine13", "pristine22", "tilted4", "pristine25", "all196", "all221")] == [94, 31, 18, 14, 13, 22, 4, 25, 196, 221], \
    {k: len(v) for k, v in subsets.items()}

# Corner maps identical to iter11-combined/eval_combined_iter11.py.
auto = json.load(open(os.path.join(ROOT, "iter11-combined", "auto-corners-196.json")))
auto.update(json.load(open(os.path.join(ROOT, "iter12-data", "auto-corners-pristine-iter12.json"))))
refit_raw = json.load(open(os.path.join(ROOT, "iter8-corners", "corners-refit-iter8.json")))
refit = {k: v["board_corners_px_refit_iter8"] for k, v in refit_raw.items()
         if isinstance(v, dict) and "board_corners_px_refit_iter8" in v}
manual = {ev.key(r): refit.get(ev.key(r), r["board_corners_px"]) for r in rows}
assert all(ev.key(r) in auto for r in rows)

model = harness.StripModel(
    os.path.join(ROOT, "iter14-train", "sim-prototype-v14", "inference_v14.py"),
    os.path.join(ROOT, "iter14-train", "model_v14_candidateG36e1a10.npz"))

def collect(rows_, corners_map):
    recs = []
    for row in rows_:
        arr = harness.warp_frame(row["frame_path"], corners_map[ev.key(row)])
        sign = 1 if row.get("positive_is_lighter", True) else -1
        probs = harness.probs_to_label_space(model.predict_probs(arr), sign)
        dp, chosen = bar.decode_totals_dp_bar(probs, bar.CANDIDATE_CONFIG)
        q = probs[24]
        _top2 = np.partition(np.asarray(q, dtype=float), -2)[-2:]
        recs.append(dict(bar_margin=float(_top2.max() - _top2.min()), source_id=row["source_id"],
                         frame=os.path.basename(row["frame_path"]),
                         truth=harness.label_strips(row), pred=dp,
                         chosen=chosen, probs=probs,
                         bar_qnet=float(q[int(dp[24]) + int(dp[25]) + 8])))
    return recs

recs = {}
for mode, cmap in (("manual", manual), ("auto", auto)):
    recs[mode] = collect(rows, cmap)
    ref = {}
    for line in open(os.path.join(ROOT, "iter14-combined",
                                  f"per-frame-v14-bardp-{mode}-221.jsonl")):
        d = json.loads(line); ref[(d["source_id"], d["frame"])] = d
    assert len(ref) == 221
    checked = 0
    for r in recs[mode]:
        k = (r["source_id"], r["frame"]); d = ref[k]; checked += 1
        assert [int(v) for v in r["pred"]] == d["pred"], (mode, k, "pred")
        assert [int(v) for v in r["truth"]] == d["truth"], (mode, k, "truth")
        assert abs(r["bar_margin"] - d["bar_margin"]) < 1e-9, (mode, k, "bar_margin")
    assert checked == 221, checked
    with open(os.path.join(HERE, f"per-frame-v14-bardp-{mode}-221-flags.jsonl"), "w") as f:
        for r in recs[mode]:
            f.write(json.dumps({
                "source_id": r["source_id"], "frame": r["frame"], "decode": "bardp",
                "pred": [int(v) for v in r["pred"]],
                "truth": [int(v) for v in r["truth"]],
                "chosen_prob": [round(float(v), 4) for v in r["chosen"]],
                "bar_q_decoded_net": round(r["bar_qnet"], 4),
                "bar_margin": r["bar_margin"],
                "wrong_strips26": [int(i) for i in range(26) if r["pred"][i] != r["truth"][i]],
            }) + "\n")
    print(mode, "collected 221, pred/truth/bar_margin match iter14-combined v14 221 exactly", flush=True)

def subset_recs(mode, name):
    keys = {(x["source_id"], os.path.basename(x["frame_path"])) for x in subsets[name]}
    return [r for r in recs[mode] if (r["source_id"], r["frame"]) in keys]

by_subset = {mode: {name: subset_recs(mode, name) for name in subsets} for mode in recs}
for mode in recs:
    assert [len(by_subset[mode][k]) for k in subsets] == [len(subsets[k]) for k in subsets]

def strips(rs):
    p = np.array([r["chosen"][:26] for r in rs], dtype=float)
    w = np.array([[r["pred"][i] != r["truth"][i] for i in range(26)] for r in rs])
    return p, w

def flag_metrics(rs, pt, nt):
    p, w = strips(rs); n = len(rs); wrong = int(w.sum())
    pri = p < pt; band = (p >= pt) & (p < nt); comb = p < nt; unf = ~comb
    f = lambda a, b: float(a / b) if b else None
    exact0 = int((~w.any(1)).sum())
    exact_pri = int((~(w & ~pri).any(1)).sum())
    exact_comb = int((~(w & unf).any(1)).sum())
    bar_p, bar_w = p[:, 24:], w[:, 24:]
    return {
        "boards": n, "sources": len({r["source_id"] for r in rs}),
        "wrong_strips": wrong, "corrections_per_board": wrong / n,
        "exact_original": f"{exact0}/{n}",
        "priority": {"flags_per_board": float(pri.sum()) / n,
                     "precision": f(int((pri & w).sum()), int(pri.sum())),
                     "recall": f(int((pri & w).sum()), wrong),
                     "checks_per_correction": f(int(pri.sum()), int((pri & w).sum()))},
        "needs_band": {"flags_per_board": float(band.sum()) / n,
                       "precision": f(int((band & w).sum()), int(band.sum())),
                       "recall_added": f(int((band & w).sum()), wrong),
                       "checks_per_correction": f(int(band.sum()), int((band & w).sum()))},
        "combined": {"flags_per_board": float(comb.sum()) / n,
                     "precision": f(int((comb & w).sum()), int(comb.sum())),
                     "recall": f(int((comb & w).sum()), wrong),
                     "checks_per_correction": f(int(comb.sum()), int((comb & w).sum()))},
        "unflagged": {"per_board": float(unf.sum()) / n,
                      "accuracy": f(int((unf & ~w).sum()), int(unf.sum())),
                      "residual_errors_per_board": float((unf & w).sum()) / n},
        "residual_after_priority_per_board": float((w & ~pri).sum()) / n,
        "exact_after_priority_only": f"{exact_pri}/{n}",
        "exact_after_combined": f"{exact_comb}/{n}",
        "bar_combined": {"flags_per_board": float((bar_p < nt).sum()) / n,
                         "precision": f(int(((bar_p < nt) & bar_w).sum()), int((bar_p < nt).sum())),
                         "recall": f(int(((bar_p < nt) & bar_w).sum()), int(bar_w.sum())),
                         "max_bar_chosen_prob": float(bar_p.max())},
    }

def pick_thresholds(rs):
    p, w = strips(rs); pf, wf = p.ravel(), w.ravel(); wrong = int(wf.sum())
    cands = np.unique(pf)
    order = np.argsort(pf); ps, ws = pf[order], wf[order]
    cum_wrong = np.concatenate([[0], np.cumsum(ws)])
    idx = np.searchsorted(ps, cands, side="left")
    tp = cum_wrong[idx]; flagged = idx
    prec = np.where(flagged > 0, tp / np.maximum(flagged, 1), 0.0)
    rec = tp / wrong
    f1 = np.where((prec + rec) > 0, 2 * prec * rec / np.maximum(prec + rec, 1e-12), 0.0)
    pri_t = float(cands[int(np.argmax(f1))])
    ok = rec >= 0.90
    assert ok.any()
    best_prec = prec[ok].max()
    need_t = float(cands[ok][prec[ok] >= best_prec - 1e-12][0])
    return pri_t, need_t

def loso(rs):
    sources = sorted({r["source_id"] for r in rs})
    folds = {}; held = []
    for s in sources:
        train = [r for r in rs if r["source_id"] != s]
        test = [r for r in rs if r["source_id"] == s]
        pt, nt = pick_thresholds(train)
        folds[s] = {"n_held": len(test), "priority": pt, "needs_check": nt}
        held += [(r, pt, nt) for r in test]
    pts = [f["priority"] for f in folds.values()]
    nts = [f["needs_check"] for f in folds.values()]
    n = len(rs); wrong = pri = pri_w = band = band_w = unf = unf_w = 0
    exact_comb = 0
    for r, pt, nt in held:
        p = np.array(r["chosen"][:26])
        w = np.array([r["pred"][i] != r["truth"][i] for i in range(26)])
        wrong += int(w.sum())
        pri += int((p < pt).sum()); pri_w += int(((p < pt) & w).sum())
        band += int(((p >= pt) & (p < nt)).sum()); band_w += int(((p >= pt) & (p < nt) & w).sum())
        unf += int((p >= nt).sum()); unf_w += int(((p >= nt) & w).sum())
        exact_comb += int(not (w & (p >= nt)).any())
    f = lambda a, b: float(a / b) if b else None
    pooled = {"boards": n, "wrong_strips": wrong,
              "priority": {"flags_per_board": pri / n, "precision": f(pri_w, pri),
                           "recall": f(pri_w, wrong)},
              "combined": {"flags_per_board": (pri + band) / n,
                           "precision": f(pri_w + band_w, pri + band),
                           "recall": f(pri_w + band_w, wrong)},
              "unflagged": {"per_board": unf / n, "accuracy": f(unf - unf_w, unf),
                            "residual_errors_per_board": unf_w / n},
              "exact_after_combined": f"{exact_comb}/{n}"}
    return {"folds": folds,
            "priority_median": float(np.median(pts)), "priority_range": [min(pts), max(pts)],
            "needs_median": float(np.median(nts)), "needs_range": [min(nts), max(nts)],
            "pooled_held_out": pooled}

OLD_V9 = {"auto": (0.49, 0.79), "manual": (0.52, 0.78)}  # current cuts, derived for v13 in iter14, comparison
OLD_BARCUT = {"auto": 0.35, "manual": 0.38}  # current bar escalation cuts, unchanged in iter14

def bar_uncertainty(rs):
    # Single signed bar observation q = probs[24] in label space.
    # Score candidates for flagging a wrong bar pair, check-only here:
    # decoded net probability, nonzero mass, top-two margin.
    import numpy as _np
    qnet, pnonzero, margin, wrong = [], [], [], []
    for r in rs:
        q = _np.asarray(r["probs"][24], dtype=float)
        net = int(r["pred"][24]) + int(r["pred"][25])  # pred[25] is negative
        qnet.append(float(q[net + 8])); pnonzero.append(float(1 - q[8]))
        top = _np.sort(q)[::-1]; margin.append(float(top[0] - top[1]))
        wrong.append(bool(r["pred"][24] != r["truth"][24] or r["pred"][25] != r["truth"][25]))
    qnet=_np.array(qnet); pnonzero=_np.array(pnonzero); margin=_np.array(margin); wrong=_np.array(wrong)
    def auc(score):
        # P(score_wrong > score_correct), ties half. None if a class empty.
        if wrong.sum()==0 or (~wrong).sum()==0: return None
        s_w, s_c = score[wrong], score[~wrong]
        return float(( (s_w[:,None] > s_c[None,:]).sum() + 0.5*(s_w[:,None]==s_c[None,:]).sum()) / (len(s_w)*len(s_c)))
    f=lambda a: float(a.mean()) if len(a) else None
    return {"boards": len(rs), "bar_pair_wrong": int(wrong.sum()),
            "mean_q_decoded_net_correct": f(qnet[~wrong]), "mean_q_decoded_net_wrong": f(qnet[wrong]),
            "mean_p_nonzero_correct": f(pnonzero[~wrong]), "mean_p_nonzero_wrong": f(pnonzero[wrong]),
            "mean_top2_margin_correct": f(margin[~wrong]), "mean_top2_margin_wrong": f(margin[wrong]),
            "auc_neg_qnet_for_wrong_pair": auc(-qnet),
            "auc_neg_margin_for_wrong_pair": auc(-margin),
            "note": "diagnostic only, no bar threshold fitted; standing always-confirm bar prompt retained regardless"}

def bar_escalation_loso(rs):
    # Development-set only: escalate both bar halves to priority tier when
    # q(decoded net) < t. t maximizes F1 for a wrong bar pair, LOSO by
    # source on expanded94, final = median rounded 2dp. Standing
    # always-confirm bar prompt is retained at every t; this only orders
    # the queue. No numeric bar score is ever displayed.
    def pick(train):
        q = np.array([r["bar_qnet"] for r in train])
        w = np.array([r["pred"][24] != r["truth"][24] or r["pred"][25] != r["truth"][25] for r in train])
        best_t, best_f1 = None, -1
        for t in np.unique(q):
            f = q < t
            tp = int((f & w).sum()); fp = int((f & ~w).sum()); fn = int((~f & w).sum())
            f1 = 2 * tp / max(2 * tp + fp + fn, 1)
            if f1 > best_f1: best_f1, best_t = f1, float(t)
        return best_t
    folds = {}
    for src in sorted({r["source_id"] for r in rs}):
        folds[src] = pick([r for r in rs if r["source_id"] != src])
    med = float(np.median(list(folds.values())))
    return {"folds": folds, "median": med, "range": [min(folds.values()), max(folds.values())],
            "final_cut": round(med, 2)}

def bar_escalation_metrics(rs, cut):
    q = np.array([r["bar_qnet"] for r in rs])
    w = np.array([r["pred"][24] != r["truth"][24] or r["pred"][25] != r["truth"][25] for r in rs])
    f = q < cut
    g = lambda a, b: float(a / b) if b else None
    return {"boards": len(rs), "escalated_boards": int(f.sum()),
            "escalation_rate": float(f.mean()), "bar_pair_wrong": int(w.sum()),
            "precision": g(int((f & w).sum()), int(f.sum())),
            "recall_wrong_pair": g(int((f & w).sum()), int(w.sum()))}

def tau_decline(rs):
    # Check only, no tuning: decline if min chosen_prob (strips 0-25) < cut
    # OR bar margin < tau. Shipped pair is cut 0.6, tau 0.55.
    p, w = strips(rs); n = len(rs)
    minconf = p.min(1); margin = np.array([r["bar_margin"] for r in rs])
    exact = ~w.any(1)
    def cell(cut, tau):
        declined = (minconf < cut) | (margin < tau)
        acc = ~declined
        return {"decline_rate": float(declined.mean()), "accepted": int(acc.sum()),
                "accepted_exact": int((acc & exact).sum()),
                "accepted_wrong": int((acc & ~exact).sum()),
                "confident_wrong": int((acc & ~exact).sum())}
    bar_wrong = np.array([r["pred"][24] != r["truth"][24] or r["pred"][25] != r["truth"][25] for r in rs])
    def auc_neg(score):
        if bar_wrong.sum() == 0 or (~bar_wrong).sum() == 0: return None
        sw, sc = score[bar_wrong], score[~bar_wrong]
        return float(((sw[:, None] > sc[None, :]).sum() + 0.5 * (sw[:, None] == sc[None, :]).sum()) / (len(sw) * len(sc)))
    return {
        "boards": n, "exact": f"{int(exact.sum())}/{n}",
        "shipped_cut0.6_tau0.55": cell(0.6, 0.55),
        "cut0.6_only_tau0": cell(0.6, 0.0),
        "tau0.55_only_cut0": cell(0.0, 0.55),
        "bar_flag_rate_tau0.55": float((margin < 0.55).mean()),
        "bar_margin": {"mean": float(margin.mean()), "median": float(np.median(margin)),
                       "max": float(margin.max()), "min": float(margin.min()),
                       "mean_correct_pair": float(margin[~bar_wrong].mean()) if (~bar_wrong).any() else None,
                       "mean_wrong_pair": float(margin[bar_wrong].mean()) if bar_wrong.any() else None,
                       "bar_pair_wrong": int(bar_wrong.sum()),
                       "auc_neg_margin_for_wrong_pair": auc_neg(-margin)},
        "max_min_chosen_prob": float(minconf.max()),
        "tau_sweep_at_cut0.6": {str(t): cell(0.6, t) for t in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.55, 0.6, 0.7, 0.8)},
        "cut_sweep_at_tau0.55": {str(c): cell(c, 0.55) for c in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7)},
        "joint_sweep": {f"cut{c}_tau{t}": cell(c, t) for c in (0.2, 0.3, 0.4, 0.5, 0.6) for t in (0.0, 0.2, 0.35, 0.55)},
    }

def calibration(rs):
    p, w = strips(rs); n = len(rs)
    minconf = p.min(1); meanconf = p.mean(1)
    exact = ~w.any(1)
    sweep = {}
    for t in (0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90):
        acc = minconf >= t
        sweep[str(t)] = {"accepted": int(acc.sum()),
                         "accepted_exact": int((acc & exact).sum()),
                         "accepted_wrong": int((acc & ~exact).sum())}
    bins = []
    pf, correct = p.ravel(), (~w).ravel()
    for lo in np.arange(0, 1.0, 0.1):
        m = (pf >= lo) & (pf < lo + 0.1 + (1e-9 if lo > 0.85 else 0))
        if m.sum():
            bins.append({"bin": f"{lo:.1f}-{(lo + 0.1):.1f}", "n": int(m.sum()),
                         "mean_chosen_prob": float(pf[m].mean()),
                         "strip_accuracy": float(correct[m].mean())})
    ece = float(sum(b["n"] * abs(b["mean_chosen_prob"] - b["strip_accuracy"])
                    for b in bins) / len(pf))
    probs = np.array([r["probs"][:26] for r in rs])
    truth_idx = np.clip(np.array([[int(r["truth"][i]) + 8 for i in range(26)]
                                  for r in rs]), 0, 16)
    p_truth = np.take_along_axis(probs, truth_idx[:, :, None], 2)[:, :, 0]
    nll = float(-np.log(np.maximum(p_truth, 1e-12)).mean())
    return {
        "boards": n, "exact": f"{int(exact.sum())}/{n}",
        "min_chosen_prob": {"mean": float(minconf.mean()),
                            "median": float(np.median(minconf)),
                            "max": float(minconf.max()), "min": float(minconf.min())},
        "decline_rate_at_0.6": float((minconf < 0.6).mean()),
        "confident_wrong_at_0.6": int(((minconf >= 0.6) & ~exact).sum()),
        "confident_wrong_strict_mean0.90_min0.75":
            int((((meanconf >= 0.90) & (minconf >= 0.75)) & ~exact).sum()),
        "acceptance_sweep_min_conf": sweep,
        "strip_accuracy_26": float(correct.mean()),
        "mean_chosen_prob_strips": float(pf.mean()),
        "sum_1_minus_p_per_board": float((1 - p).sum(1).mean()),
        "wrong_strips_per_board": float(w.sum(1).mean()),
        "chosen_prob_reliability_bins": bins, "chosen_prob_ece": ece,
        "truth_nll_at_T1.12": nll,
    }

def fit_temperature(rs):
    probs = np.array([r["probs"][:26] for r in rs], dtype=np.float64)
    truth_idx = np.clip(np.array([[int(r["truth"][i]) + 8 for i in range(26)]
                                  for r in rs]), 0, 16)
    logp = np.log(np.maximum(probs, 1e-12))
    def nll(T):
        z = logp * (1.12 / T)
        z = z - z.max(2, keepdims=True)
        lse = np.log(np.exp(z).sum(2))
        zt = np.take_along_axis(z, truth_idx[:, :, None], 2)[:, :, 0]
        return float(-(zt - lse).mean())
    grid = np.arange(0.3, 3.01, 0.01)
    vals = [nll(T) for T in grid]
    T = float(grid[int(np.argmin(vals))])
    return T, nll(T), nll(1.12), nll(1.0)

out = {"note": "candidate v14 point G36e1a10 plus bar F2e2a275 plus bar DP (single signed observation, bar_pair_gamma 2.0) plus bar margin tau 0.55 flag "
               "thresholds re-derived LOSO on expanded94 only (development set, 14 sources); "
               "unseen31/additions18/pristine14/pristine13/pristine22/tilted4/pristine25/all196/all221 are frozen-threshold "
               "check-only cells and influenced no threshold, temperature, tau, decline, or model choice; "
               "pristine38 and iter14/15/16 sources excluded by exact all221 key restriction before inference, never scored; "
               "chosen_prob at shipped T=1.12, strips 0 to 25; decline 0.6 plus tau 0.55 checked not re-tuned; mandatory review",
       "protocol": "priority max strip F1, needs-check max precision s.t. recall>=0.90, "
                   "candidates unique chosen_prob, final = LOSO median rounded 2dp (iter7 protocol)",
       "regeneration_assert": "pred/truth/bar_margin match iter14-combined per-frame-v14-bardp-{auto,manual}-221.jsonl on all 221 frames both modes; rows restricted to exact all221 keys before inference so pristine38/iter14/15/16 sources never scored; iter14-combined files carry no chosen_prob so scores regenerated here",
       "modes": {}}
for mode in ("auto", "manual"):
    exp = by_subset[mode]["expanded94"]
    lo = loso(exp)
    pt = round(lo["priority_median"], 2); nt = round(lo["needs_median"], 2)
    temp_folds = {}
    for s in sorted({r["source_id"] for r in exp}):
        T, _, _, _ = fit_temperature([r for r in exp if r["source_id"] != s])
        temp_folds[s] = T
    T_all, nll_T, nll_ship, nll_1 = fit_temperature(exp)
    m = {"loso_expanded94": lo,
         "final_thresholds": {"priority": pt, "needs_check": nt},
         "current_thresholds_derived_for_v13": {"priority": OLD_V9[mode][0], "needs_check": OLD_V9[mode][1], "bar_escalation_cut": OLD_BARCUT[mode]},
         "flags_frozen_candidate_thresholds": {name: flag_metrics(by_subset[mode][name], pt, nt)
                                         for name in subsets},
         "flags_current_thresholds_on_candidate": {name: flag_metrics(by_subset[mode][name], *OLD_V9[mode])
                                            for name in subsets},
         "calibration": {name: calibration(by_subset[mode][name]) for name in subsets},
         "bar_uncertainty": {name: bar_uncertainty(by_subset[mode][name]) for name in subsets},
         "bar_escalation_loso_expanded94": bar_escalation_loso(exp),
         "temperature_loso_expanded94": {
             "fold_T": temp_folds,
             "median": float(np.median(list(temp_folds.values()))),
             "range": [min(temp_folds.values()), max(temp_folds.values())],
             "global_fit_T_expanded94_dev": T_all,
             "nll_at_global_T": nll_T, "nll_at_shipped_1.12": nll_ship,
             "nll_at_1.0": nll_1}}
    bcut = m["bar_escalation_loso_expanded94"]["final_cut"]
    m["bar_escalation_check_only"] = {name: bar_escalation_metrics(by_subset[mode][name], bcut)
                                      for name in subsets}
    m["bar_escalation_current_cut_check_only"] = {name: bar_escalation_metrics(by_subset[mode][name], OLD_BARCUT[mode])
                                      for name in subsets}
    m["tau_decline_check_only"] = {name: tau_decline(by_subset[mode][name]) for name in subsets}
    print(f"   bar escalation cut {bcut} (LOSO median {m['bar_escalation_loso_expanded94']['median']:.3f} "
          f"range {m['bar_escalation_loso_expanded94']['range'][0]:.3f}-{m['bar_escalation_loso_expanded94']['range'][1]:.3f}) "
          f"unseen31 {m['bar_escalation_check_only']['unseen31']} pristine22 {m['bar_escalation_check_only']['pristine22']}")
    out["modes"][mode] = m
    print(f"\n== {mode}: priority {pt} (median {lo['priority_median']:.3f} range "
          f"{lo['priority_range'][0]:.3f}-{lo['priority_range'][1]:.3f}) "
          f"needs {nt} (median {lo['needs_median']:.3f} range "
          f"{lo['needs_range'][0]:.3f}-{lo['needs_range'][1]:.3f})")
    print(f"   temp LOSO median {m['temperature_loso_expanded94']['median']:.2f} "
          f"range {m['temperature_loso_expanded94']['range']} global {T_all:.2f}")
    for name in subsets:
        x = m["flags_frozen_candidate_thresholds"][name]
        print(f"  {name:14s} pri {x['priority']['flags_per_board']:.2f}/bd "
              f"P{100 * x['priority']['precision']:.1f} R{100 * x['priority']['recall']:.1f} | "
              f"comb {x['combined']['flags_per_board']:.2f}/bd "
              f"P{100 * x['combined']['precision']:.1f} R{100 * x['combined']['recall']:.1f} | "
              f"resid {x['unflagged']['residual_errors_per_board']:.2f}/bd "
              f"unf-acc {100 * x['unflagged']['accuracy']:.1f}% "
              f"exact-after {x['exact_after_combined']} (orig {x['exact_original']})")
    c = m["calibration"]["expanded94"]
    print(f"   calib expanded94: max minconf {c['min_chosen_prob']['max']:.3f} "
          f"decline {c['decline_rate_at_0.6']:.3f} ECE {c['chosen_prob_ece']:.3f} "
          f"NLL {c['truth_nll_at_T1.12']:.3f} mean p {c['mean_chosen_prob_strips']:.3f} "
          f"strip acc {c['strip_accuracy_26']:.3f} "
          f"sum(1-p)/bd {c['sum_1_minus_p_per_board']:.2f} vs wrong/bd "
          f"{c['wrong_strips_per_board']:.2f}")

json.dump(out, open(os.path.join(HERE, "metrics-flags-iter16.json"), "w"), indent=1)
print("\nwrote metrics-flags-iter16.json")
