#!/usr/bin/env python3
"""Real-frame evaluation for v5, iteration 5 worker A.

Same 77 labeled frames for every model, labels from the snapshot taken
at worker start (labels-snapshot-iter5-start.jsonl in this directory;
another worker is rechecking labels in parallel, so the snapshot is
the fixed reference for these numbers). Manual corners and iter4 auto
corners (corner_detect_v4, cached to auto-corners-77.json), totals DP
decoding, decline threshold 0.6 on minimum chosen-class confidence,
exact means all 24 points and both bar counts correct. Frames are
local evaluation data only; never commit or redistribute them. No
real labels are used for training. Metrics selected or tuned on these
77 frames (including temperature and any acceptance threshold) are
development-set metrics, not held-out claims. Mandatory human review
is retained; declining routes a board to review.

Models:
  v4            inference_v4 + model_v4.npz (old asymmetric geometry)
  v4w_v5geom    v4 weights through inference_v5 (symmetric extraction,
                no retraining; diagnostic)
  v5_phaseA     inference_v5 + model_v5_phaseA.npz
  v5            inference_v5 + model_v5.npz (final)

Also: LOSO temperature refit for v5 (fit on other sources, apply to
the held-out source; pooled NLL and ECE versus T=1 and T=1.46), a
global temperature fit on all 77 (development-set), and acceptance
precision at minimum-confidence thresholds 0.6..0.95 without
weakening the 0.6 decline bar.

Writes metrics-real-v5.json, per-frame-v5-manual.jsonl,
per-frame-v5-auto.jsonl (plus v4 equivalents), and RESULTS-v5.md.
"""

import hashlib
import importlib.util
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "iter4-corners"))
import inference_v5 as inf5  # noqa: E402

HARNESS = os.path.join(HERE, "..", "iter3-eval", "eval_real.py")
LABELS = os.path.join(HERE, "labels-snapshot-iter5-start.jsonl")
DECLINE = 0.6


def load_harness():
    spec = importlib.util.spec_from_file_location("eval_real", HARNESS)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class PowerModel:
    """Wrap a StripModel, raising probs to a power and renormalizing.

    Inference modules apply temperature T_const, so exponent T_const
    recovers raw probs and exponent T_const / T_new applies T_new.
    """

    def __init__(self, inner, exponent):
        self.inner = inner
        self.exponent = exponent

    def predict_probs(self, rectified):
        p = np.maximum(self.inner.predict_probs(rectified), 1e-12)
        q = p ** self.exponent
        return q / q.sum(axis=1, keepdims=True)


def extra_metrics(records):
    pred = np.array([r["pred"] for r in records])
    truth = np.array([r["truth"] for r in records])
    pts_pred, pts_truth = pred[:, :24], truth[:, :24]
    occ = pts_truth != 0
    return {
        "occupied_accuracy": float((pts_pred[occ] == pts_truth[occ]).mean()),
        "occupied_n": int(occ.sum()),
        "occupied_to_empty": int((occ & (pts_pred == 0)).sum()),
        "empty_accuracy": float(
            (pts_pred[~occ] == 0).mean()) if (~occ).any() else None,
        "empty_n": int((~occ).sum()),
        "bar_accuracy": float((pred[:, 24:26] == truth[:, 24:26]).mean()),
        "bar_nonzero_truth_n": int((truth[:, 24:26] != 0).sum()),
        "bar_nonzero_correct": int(
            ((truth[:, 24:26] != 0)
             & (pred[:, 24:26] == truth[:, 24:26])).sum()),
    }


def acceptance(records):
    """Precision on accepted subset at min-confidence thresholds.

    Thresholds start at the 0.6 decline bar and only go up; nothing
    here weakens the bar. Exact precision is exact boards among
    accepted; per-point is over accepted boards.
    """
    pred = np.array([r["pred"] for r in records])
    truth = np.array([r["truth"] for r in records])
    chosen = np.array([r["chosen_prob"] for r in records])
    conf_min = chosen[:, :26].min(axis=1)
    conf_mean = chosen[:, :26].mean(axis=1)
    exact = ~(pred[:, :26] != truth[:, :26]).any(axis=1)
    per_point_board = (pred[:, :24] == truth[:, :24]).mean(axis=1)
    out = {}
    for t in (0.6, 0.7, 0.8, 0.85, 0.9, 0.95):
        acc = conf_min >= t
        out[f"min_conf>={t}"] = {
            "accepted": int(acc.sum()),
            "exact_among_accepted": (float(exact[acc].mean())
                                     if acc.any() else None),
            "per_point_among_accepted": (float(per_point_board[acc].mean())
                                         if acc.any() else None),
            "wrong_accepted": int((acc & ~exact).sum()),
        }
    for t in (0.85, 0.9, 0.95):
        acc = (conf_mean >= t) & (conf_min >= DECLINE)
        out[f"mean_conf>={t}_and_min>=0.6"] = {
            "accepted": int(acc.sum()),
            "exact_among_accepted": (float(exact[acc].mean())
                                     if acc.any() else None),
            "per_point_among_accepted": (float(per_point_board[acc].mean())
                                         if acc.any() else None),
            "wrong_accepted": int((acc & ~exact).sum()),
        }
    out["conf_min_max"] = float(conf_min.max())
    out["conf_min_median"] = float(np.median(conf_min))
    out["conf_mean_max"] = float(conf_mean.max())
    return out


def temper(probs, temperature):
    q = np.maximum(probs, 1e-12) ** (1.0 / temperature)
    return q / q.sum(axis=-1, keepdims=True)


def nll_ece(probs_label_list, truths, temperature):
    """Strip NLL (truth class, strips 0..25) and ECE of argmax conf."""
    nlls, confs, correct = [], [], []
    for probs, truth in zip(probs_label_list, truths):
        q = temper(probs[:26], temperature)
        idx = np.clip(truth[:26] + 8, 0, 16)
        nlls.append(-np.log(np.maximum(q[np.arange(26), idx], 1e-12)))
        confs.append(q.max(axis=1))
        correct.append((q.argmax(axis=1) - 8) == truth[:26])
    nll = float(np.concatenate(nlls).mean())
    conf = np.concatenate(confs)
    corr = np.concatenate(correct).astype(float)
    ece = 0.0
    for lo in np.arange(0, 1.0, 0.1):
        m = (conf >= lo) & (conf < lo + 0.1 if lo < 0.9 else conf <= 1.0)
        if m.any():
            ece += m.mean() * abs(conf[m].mean() - corr[m].mean())
    return nll, float(ece)


def fit_temperature(probs_label_list, truths):
    grid = np.concatenate([np.arange(0.5, 3.01, 0.02),
                           np.arange(3.1, 5.01, 0.1)])
    best_t, best_nll = None, None
    for t in grid:
        nll, _ = nll_ece(probs_label_list, truths, float(t))
        if best_nll is None or nll < best_nll:
            best_t, best_nll = float(t), nll
    return best_t, best_nll


def loso_temperature(records_raw):
    """records_raw carry raw (untempered) probs_label. Fit T on all
    sources except one, evaluate pooled on held-out sources."""
    sources = sorted({r["source_id"] for r in records_raw})
    per_source_t = {}
    held_probs, held_truths, held_temps = [], [], []
    for src in sources:
        train = [r for r in records_raw if r["source_id"] != src]
        test = [r for r in records_raw if r["source_id"] == src]
        t_fit, _ = fit_temperature([r["probs_label"] for r in train],
                                   [r["truth"] for r in train])
        per_source_t[src] = {"fitted_T_on_others": t_fit,
                             "n_held_out": len(test)}
        for r in test:
            held_probs.append(r["probs_label"])
            held_truths.append(r["truth"])
            held_temps.append(t_fit)
    # Pooled LOSO NLL/ECE with each frame at its held-out T.
    nlls, confs, correct = [], [], []
    for probs, truth, t in zip(held_probs, held_truths, held_temps):
        q = temper(probs[:26], t)
        idx = np.clip(truth[:26] + 8, 0, 16)
        nlls.append(-np.log(np.maximum(q[np.arange(26), idx], 1e-12)))
        confs.append(q.max(axis=1))
        correct.append((q.argmax(axis=1) - 8) == truth[:26])
    conf = np.concatenate(confs)
    corr = np.concatenate(correct).astype(float)
    ece = 0.0
    for lo in np.arange(0, 1.0, 0.1):
        m = (conf >= lo) & (conf < lo + 0.1 if lo < 0.9 else conf <= 1.0)
        if m.any():
            ece += m.mean() * abs(conf[m].mean() - corr[m].mean())
    all_probs = [r["probs_label"] for r in records_raw]
    all_truths = [r["truth"] for r in records_raw]
    global_t, global_nll = fit_temperature(all_probs, all_truths)
    out = {
        "per_source": per_source_t,
        "loso_T_median": float(np.median(
            [v["fitted_T_on_others"] for v in per_source_t.values()])),
        "loso_T_range": [float(min(v["fitted_T_on_others"]
                                   for v in per_source_t.values())),
                         float(max(v["fitted_T_on_others"]
                                   for v in per_source_t.values()))],
        "loso_pooled_nll": float(np.concatenate(nlls).mean()),
        "loso_pooled_ece": float(ece),
        "global_fit_T_all_frames_development_set": global_t,
        "global_fit_nll": global_nll,
    }
    for t in (1.0, 1.46):
        nll, e = nll_ece(all_probs, all_truths, t)
        out[f"nll_at_T_{t}"] = nll
        out[f"ece_at_T_{t}"] = e
    nll, e = nll_ece(all_probs, all_truths, global_t)
    out["ece_at_global_T"] = e
    return out


def record_jsonable(harness, r):
    d = harness.record_to_jsonable(r)
    d["probs_label"] = [[round(float(v), 6) for v in row]
                        for row in r["probs_label"]]
    return d


def main():
    harness = load_harness()
    rows = harness.load_labels(LABELS)
    with open(LABELS, "rb") as f:
        labels_sha = hashlib.sha256(f.read()).hexdigest()
    print(f"{len(rows)} labeled real frames from snapshot {labels_sha[:12]}")
    # Auto corners: iter4 detector, cached. Weights were tuned on these
    # frames in iteration 4, so auto-corner metrics are development-set.
    cache_path = os.path.join(HERE, "auto-corners-77.json")
    auto = {}
    if os.path.exists(cache_path):
        with open(cache_path) as f:
            auto = {tuple(k.split("|", 1)): [tuple(c) for c in v]
                    for k, v in json.load(f).items()}
    need = [(r["source_id"], os.path.basename(r["frame_path"]))
            for r in rows
            if (r["source_id"], os.path.basename(r["frame_path"]))
            not in auto]
    if need:
        import corner_detect_v4 as C
        by_key = {(r["source_id"], os.path.basename(r["frame_path"])): r
                  for r in rows}
        for key in need:
            corners, score, info = C.detect_corners(
                by_key[key]["frame_path"], return_info=True)
            auto[key] = [tuple(float(v) for v in c) for c in corners]
            print("auto corners", key, flush=True)
        with open(cache_path, "w") as f:
            json.dump({"|".join(k): [list(c) for c in v]
                       for k, v in auto.items()}, f, indent=1)
    print(f"auto corners ready {len(auto)}")

    v4_inf = os.path.join(HERE, "..", "sim-prototype-v4", "inference_v4.py")
    v4_model = os.path.join(HERE, "..", "sim-prototype-v4", "model_v4.npz")
    models = {
        "v4": harness.StripModel(v4_inf, v4_model),
        "v4w_v5geom": harness.StripModel(
            os.path.join(HERE, "inference_v5.py"), v4_model),
    }
    if os.path.exists(os.path.join(HERE, "model_v5_phaseA.npz")):
        models["v5_phaseA"] = harness.StripModel(
            os.path.join(HERE, "inference_v5.py"),
            os.path.join(HERE, "model_v5_phaseA.npz"))
    for extra in ("v5_phaseB", "v5_phaseC"):
        path = os.path.join(HERE, f"model_{extra}.npz")
        if os.path.exists(path):
            models[extra] = harness.StripModel(
                os.path.join(HERE, "inference_v5.py"), path)
    if os.path.exists(os.path.join(HERE, "model_v5.npz")):
        models["v5"] = harness.StripModel(
            os.path.join(HERE, "inference_v5.py"),
            os.path.join(HERE, "model_v5.npz"))

    results = {"config": {
        "labels_snapshot": LABELS, "labels_sha256": labels_sha,
        "n_labeled": len(rows), "decode": "totals DP",
        "decline_threshold": DECLINE,
        "temperature_inference_v5": inf5.TEMPERATURE,
        "note": "development-set metrics; labels snapshot at worker "
                "start; auto corner weights tuned on these frames in "
                "iteration 4; mandatory review retained",
    }, "models": {}}
    records_store = {}
    for name, model in models.items():
        results["models"][name] = {}
        for corner_name, override in (
                ("manual", None),
                ("auto", lambda row, corners: auto[
                    (row["source_id"],
                     os.path.basename(row["frame_path"]))])):
            records = harness.collect_predictions(
                rows, model, decode="dp", corners_override=override)
            records_store[(name, corner_name)] = records
            ev = harness.evaluate(records, decline_threshold=DECLINE)
            ev["overall"].update(extra_metrics(records))
            ev["acceptance"] = acceptance(records)
            results["models"][name][corner_name] = ev
            o = ev["overall"]
            print(f"{name} {corner_name}: exact {o['exact_count']}/{o['n']} "
                  f"per-point {100 * o['per_point']:.1f}% "
                  f"corrections {o['mean_corrections']:.2f} "
                  f"decline {100 * o['decline_rate']:.1f}% "
                  f"confident-wrong {o['confident_wrong']} "
                  f"occ-to-empty {o['occupied_to_empty']}")
            if name in ("v4", "v5"):
                path = os.path.join(
                    HERE, f"per-frame-{name}-{corner_name}.jsonl")
                with open(path, "w") as f:
                    for r in records:
                        f.write(json.dumps(record_jsonable(harness, r))
                                + "\n")
    # LOSO temperature for v5 from raw probs (invert inference T).
    if "v5" in models:
        results["temperature_v5"] = {}
        for corner_name, override in (
                ("manual", None),
                ("auto", lambda row, corners: auto[
                    (row["source_id"],
                     os.path.basename(row["frame_path"]))])):
            raw_model = PowerModel(models["v5"], inf5.TEMPERATURE)
            raw_records = harness.collect_predictions(
                rows, raw_model, decode="dp", corners_override=override)
            lt = loso_temperature(raw_records)
            results["temperature_v5"][corner_name] = lt
            print(f"temperature v5 {corner_name}: LOSO median T "
                  f"{lt['loso_T_median']:.2f} range {lt['loso_T_range']} "
                  f"global fit T "
                  f"{lt['global_fit_T_all_frames_development_set']:.2f} "
                  f"LOSO NLL {lt['loso_pooled_nll']:.4f} ECE "
                  f"{lt['loso_pooled_ece']:.4f} (T=1.46 NLL "
                  f"{lt['nll_at_T_1.46']:.4f} ECE {lt['ece_at_T_1.46']:.4f})")
    with open(os.path.join(HERE, "metrics-real-v5.json"), "w") as f:
        json.dump(results, f, indent=1)
    write_results(results)
    print("wrote metrics-real-v5.json and RESULTS-v5.md")


def fmt_pct(x):
    return "n/a" if x is None else f"{100 * x:.1f}%"


def write_results(results):
    cfg = results["config"]
    L = []
    L.append("# Board vision v5 results (iteration 5, worker A)")
    L.append("")
    L.append("Geometry fix plus registration-robust retrain, warm-started")
    L.append("from v4. Mandatory human review retained; decline threshold")
    L.append("0.6 unchanged. Downloaded frames are local evaluation data")
    L.append("only, never committed. No synthetic number below is a")
    L.append("real-accuracy claim, and no real number is a synthetic one.")
    L.append("")
    L.append("## Geometry change")
    L.append("")
    L.append("Field rect from the real-frame warp is unchanged:")
    L.append("x 24..312, y 20..250, center x 168. Strip centers changed")
    L.append("consistently in renderer, inference extraction, and eval:")
    L.append("")
    L.append("- Old (v1 to v4): left `35 + 22*i` (35..145), right")
    L.append("  `197 + 22*i` (197..307), bar 174. Left margin 11 px,")
    L.append("  right margin 5 px, block midpoint 171, bar 6 px right of")
    L.append("  field center.")
    L.append("- New (v5): left `38 + 22*i` (38..148), right `188 + 22*i`")
    L.append("  (188..298), bar 168. Both outer margins 14 px, bar 20 px")
    L.append("  from each adjacent point center, bar at field center.")
    L.append("- Tray center stays 326 (panel 312..340, outside field).")
    L.append("")
    L.append("Why: a symmetric board warped onto the field rect puts its")
    L.append("centers at the v5 coordinates. The old geometry taught the")
    L.append("model stacks up to 9 px right of where real boards put")
    L.append("them, worst at the right edge, matching the iteration 4")
    L.append("diagnosis (occupied predicted empty 401/670 errors, right")
    L.append("half occupied accuracy collapsing toward column 11).")
    L.append("")
    L.append("## Training changes")
    L.append("")
    L.append("- Systematic per-board registration randomization: pitch")
    L.append("  scale about 0.90..1.04 about field center, tray/rail-")
    L.append("  inclusive corner modes correlating pitch shrink with")
    L.append("  global dx, independent left/right block offsets")
    L.append("  plus/minus 6 px, global dx plus/minus 8 and dy")
    L.append("  plus/minus 6, stack base inset 0..8 px per row, wider")
    L.append("  field inset variation, warp anisotropy sx/sy about")
    L.append("  0.80..1.25 plus keystone asymmetry jitter. A reg_mix")
    L.append("  extraction variant adds the same systematic offsets at")
    L.append("  crop time on top of mirror flip and photometric jitter.")
    L.append("- Real-board themes at 40 percent of training themes: dark")
    L.append("  saturated fields (navy, green, purple, grey, teal),")
    L.append("  points white/cream versus red/black/blue/orange, checker")
    L.append("  color equal to one point color on 19 of 20 real themes,")
    L.append("  small luminance-gap pairs (red/black gap about 57,")
    L.append("  green/orange about 29, mint/gray about 80) with sign by")
    L.append("  luminance ordering.")
    L.append("- Checker diameter mostly 20..26 px; stack spacing mostly")
    L.append("  0.75..1.15 times diameter (separated stacks).")
    L.append("- Bar upweighted: position sampling weight up about 3.6x,")
    L.append("  loss factor x3 for nonzero bar, x1.2 empty bar, x1.5")
    L.append("  occupied points.")
    syn_path = os.path.join(HERE, "metrics-v5.json")
    syn = None
    if os.path.exists(syn_path):
        with open(syn_path) as f:
            syn = json.load(f)
        L.append(f"- Bounded CPU run: phase A {syn['phase_a_boards']} "
                 f"boards x2 variants, {syn['phase_a_epochs']} epochs, "
                 f"lr {syn['phase_a_lr']}; phase B "
                 f"{syn['phase_b_boards']} boards x2 plus replay, "
                 f"{syn['phase_b_epochs']} epochs, lr "
                 f"{syn['phase_b_lr']}. Render plus train wall "
                 f"{syn['wall_seconds_total']:.0f}s total script time "
                 f"(phase A render {syn['phase_a_render_seconds']:.0f}s, "
                 f"train {syn['phase_a_train_seconds']:.0f}s; phase B "
                 f"render {syn['phase_b_render_seconds']:.0f}s, train "
                 f"{syn['phase_b_train_seconds']:.0f}s). Reduced from")
        L.append("  the v4 run (8000 + 3200 boards) to fit the time box")
        L.append("  on a shared 4 CPU VM; see caveats.")
    pc_path = os.path.join(HERE, "phase-c.json")
    if os.path.exists(pc_path):
        with open(pc_path) as f:
            pc = json.load(f)
        L.append(f"- Phase C mild-registration fine-tune: "
                 f"{pc['phase_c_boards']} boards x2 variants "
                 f"(id + reg_mild), {pc['epochs']} epochs, lr "
                 f"{pc['lr']}, wall {pc['wall_seconds']:.0f}s. Broad")
        L.append("  phase A/B registration compounding made synthetic")
        L.append("  slices very hard; phase C is a curriculum step at")
        L.append("  moderate registration error. Choosing between phase")
        L.append("  B and C on these 77 frames is development-set")
        L.append("  selection, flagged as such.")
    L.append("")
    L.append("## Real frames, 77 labeled, totals DP, decline 0.6")
    L.append("")
    L.append(f"Labels: snapshot at worker start, sha256 "
             f"`{cfg['labels_sha256'][:16]}...`, "
             f"{cfg['n_labeled']} labeled rows. A parallel worker is")
    L.append("rechecking labels; these numbers use the snapshot as-is.")
    L.append("Auto corners are the iteration 4 detector, whose weights")
    L.append("were tuned on these frames, so auto-corner rows are")
    L.append("development-set metrics. Temperature and acceptance")
    L.append("thresholds below are also development-set. Exact means")
    L.append("all 24 points and both bar counts correct.")
    L.append("")
    L.append("| Model | Corners | Exact | Per-point | Mean corrections | "
             "Decline | Confident-wrong | Occupied acc | "
             "Occupied-to-empty | Empty acc | Bar acc |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|")
    labels = {"v4": "v4", "v4w_v5geom": "v4 weights, v5 geometry",
              "v5_phaseA": "v5 phase A", "v5_phaseB": "v5 phase B",
              "v5_phaseC": "v5 phase C mild", "v5": "v5 final"}
    for name in ("v4", "v4w_v5geom", "v5_phaseA", "v5_phaseB",
                 "v5_phaseC", "v5"):
        if name not in results["models"]:
            continue
        for corner in ("manual", "auto"):
            o = results["models"][name][corner]["overall"]
            L.append(
                f"| {labels[name]} | {corner} | "
                f"{o['exact_count']}/{o['n']} | {fmt_pct(o['per_point'])} | "
                f"{o['mean_corrections']:.2f} | "
                f"{fmt_pct(o['decline_rate'])} | {o['confident_wrong']} | "
                f"{fmt_pct(o['occupied_accuracy'])} | "
                f"{o['occupied_to_empty']}/{o['occupied_n']} | "
                f"{fmt_pct(o['empty_accuracy'])} | "
                f"{fmt_pct(o['bar_accuracy'])} |")
    L.append("")
    if "v5" in results["models"]:
        L.append("Per-source per-point, v5 final manual corners:")
        L.append("")
        ps = results["models"]["v5"]["manual"]["per_source"]
        ps4 = results["models"]["v4"]["manual"]["per_source"]
        for src in sorted(ps):
            L.append(f"- {src} ({ps[src]['n']}): v4 "
                     f"{fmt_pct(ps4[src]['per_point'])} to v5 "
                     f"{fmt_pct(ps[src]['per_point'])}, exact "
                     f"{ps[src]['exact_count']}/{ps[src]['n']}")
        L.append("")
    if "temperature_v5" in results:
        L.append("## Temperature refit (LOSO, development-set)")
        L.append("")
        L.append(f"inference_v5.py TEMPERATURE = "
                 f"{cfg['temperature_inference_v5']}. Decline threshold")
        L.append("stays 0.6 and confident-wrong must stay 0 at that")
        L.append("temperature; see the table above.")
        L.append("")
        for corner in ("manual", "auto"):
            lt = results["temperature_v5"][corner]
            L.append(f"- {corner}: LOSO fitted T median "
                     f"{lt['loso_T_median']:.2f}, range "
                     f"{lt['loso_T_range'][0]:.2f}.."
                     f"{lt['loso_T_range'][1]:.2f}; pooled LOSO NLL "
                     f"{lt['loso_pooled_nll']:.4f}, ECE "
                     f"{lt['loso_pooled_ece']:.4f}. Global fit on all 77 "
                     f"(development-set) T = "
                     f"{lt['global_fit_T_all_frames_development_set']:.2f}, "
                     f"NLL {lt['global_fit_nll']:.4f}, ECE "
                     f"{lt['ece_at_global_T']:.4f}. At T = 1.46: NLL "
                     f"{lt['nll_at_T_1.46']:.4f}, ECE "
                     f"{lt['ece_at_T_1.46']:.4f}. At T = 1: NLL "
                     f"{lt['nll_at_T_1.0']:.4f}, ECE "
                     f"{lt['ece_at_T_1.0']:.4f}.")
        L.append("")
    if "v5" in results["models"]:
        L.append("## Acceptance precision at high confidence")
        L.append("")
        L.append("Accepting only boards whose minimum strip confidence")
        L.append("clears a threshold at or above the 0.6 decline bar.")
        L.append("The bar is not weakened; thresholds only go up.")
        L.append("")
        for corner in ("manual", "auto"):
            acc = results["models"]["v5"][corner]["acceptance"]
            L.append(f"v5 {corner} corners (max min-confidence "
                     f"{acc['conf_min_max']:.3f}, median "
                     f"{acc['conf_min_median']:.3f}, max mean confidence "
                     f"{acc['conf_mean_max']:.3f}):")
            L.append("")
            L.append("| Rule | Accepted | Exact among accepted | "
                     "Per-point among accepted | Wrong accepted |")
            L.append("|---|---|---|---|---|")
            for rule, v in acc.items():
                if not isinstance(v, dict):
                    continue
                L.append(f"| {rule} | {v['accepted']} | "
                         f"{fmt_pct(v['exact_among_accepted'])} | "
                         f"{fmt_pct(v['per_point_among_accepted'])} | "
                         f"{v['wrong_accepted']} |")
            L.append("")
    if syn is not None:
        L.append("## Synthetic held-out sanity slices (v5 renderer)")
        L.append("")
        L.append("Fresh seeds disjoint from training, "
                 f"{syn['n_test_per_slice']} boards per slice. Synthetic")
        L.append("only; the v5 renderer includes registration")
        L.append("randomization, so slices are harder than v4 slices and")
        L.append("not directly comparable to v4 synthetic numbers. Table")
        L.append("is the final phase C model on the same slice seeds as")
        L.append("phase A/B (metrics-v5.json after_phase_c). Full")
        L.append("phase A/B table in RESULTS-v5-synthetic.md.")
        L.append("")
        L.append("| Slice | Exact | Totals-DP exact | Per-point | "
                 "Mean corrections | Wrong-confident | Decline 0.6 |")
        L.append("|---|---|---|---|---|---|---|")
        for name, r in syn.get("after_phase_c", syn["after_phase_b"]).items():
            L.append(f"| {name} | {fmt_pct(r['exact_rate'])} | "
                     f"{fmt_pct(r['exact_rate_totals_dp'])} | "
                     f"{fmt_pct(r['per_point_accuracy'])} | "
                     f"{r['mean_corrections_strips']:.2f} | "
                     f"{r['wrong_confident_count']} | "
                     f"{fmt_pct(r['decline_rate_minconf_0.6'])} |")
        L.append("")
    L.append("## Caveats")
    L.append("")
    L.append("- 77 frames, 11 sources, correlated within source; label")
    L.append("  recheck in parallel may move these numbers. Snapshot")
    L.append("  labels are the fixed reference here.")
    L.append("- Auto-corner weights, temperature, and acceptance")
    L.append("  thresholds are tuned or selected on these frames:")
    L.append("  development-set metrics, not held-out claims.")
    L.append("- Bounded training run, smaller than v4, on shared CPU;")
    L.append("  the model is likely still undertrained. More boards and")
    L.append("  epochs at the v5 geometry are the obvious next step if")
    L.append("  the direction is right.")
    L.append("- Sign convention still comes from the eval color-name")
    L.append("  rule; small luminance-gap pairs can flip sign there")
    L.append("  regardless of the model.")
    L.append("- Exact-board rate remains far from the target bar unless")
    L.append("  the table above says otherwise; mandatory review and")
    L.append("  the 0.6 decline bar stay in place either way.")
    L.append("")
    L.append("## Files")
    L.append("")
    L.append("- prototype_v5.py, inference_v5.py, eval_v5.py")
    L.append("- model_v5.npz, model_v5_phaseA.npz")
    L.append("- metrics-v5.json, RESULTS-v5-synthetic.md (synthetic)")
    L.append("- metrics-real-v5.json, per-frame-v5-manual.jsonl,")
    L.append("  per-frame-v5-auto.jsonl, per-frame-v4-manual.jsonl,")
    L.append("  per-frame-v4-auto.jsonl (with label-space probs)")
    L.append("- labels-snapshot-iter5-start.jsonl, auto-corners-77.json")
    L.append("")
    with open(os.path.join(HERE, "RESULTS-v5.md"), "w") as f:
        f.write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
