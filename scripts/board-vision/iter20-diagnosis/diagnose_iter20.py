#!/usr/bin/env python3
"""Iter20 diagnosis: blue-gray vs black occupied collapse.

Descriptive re-aggregation of EXISTING v14 per-frame prediction files
only (iter14 all221, iter15-19 pristine first-eval). No new scoring of
real frames, no tuning or selection on all221/pristine/honest sets.
Plus a synthetic positive-luminance sweep with the standalone iter18
renderer and frozen v14, diagnostic only. Synthetic is not real
accuracy. Mandatory review retained. No em dashes.
Japan F12tRMaLh6w is sign-ambiguous: reported separately, excluded
from pooled sign/luminance correlations.
"""
import json, os, sys, collections, math
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("OMP_NUM_THREADS", "2")
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
JAPAN = "F12tRMaLh6w"

def load_jsonl(p):
    with open(p) as f:
        return [json.loads(l) for l in f if l.strip()]

def tax(rows):
    """Taxonomy on 24 points from pred/truth lists (len 28)."""
    cells = [(t, p, i) for r in rows for i, (t, p) in
             enumerate(zip(r["truth"][:24], r["pred"][:24]))]
    def grp(sel):
        c = [x for x in cells if sel(x[0])]
        n = len(c)
        if not n: return {"n": 0}
        return {"n": n,
                "exact": sum(p == t for t, p, i in c),
                "acc": sum(p == t for t, p, i in c) / n,
                "to_empty": sum(p == 0 for t, p, i in c if t != 0),
                "to_empty_rate": (sum(p == 0 for t, p, i in c if t != 0) / n
                                  if any(t != 0 for t, p, i in c) else None),
                "flip": sum(p != 0 and (p > 0) != (t > 0) for t, p, i in c if t != 0),
                "flip_rate": (sum(p != 0 and (p > 0) != (t > 0)
                                  for t, p, i in c if t != 0) / n
                              if any(t != 0 for t, p, i in c) else None),
                "wrong_height": sum(p != 0 and (p > 0) == (t > 0) and p != t
                                    for t, p, i in c if t != 0)}
    out = {"frames": len(rows),
           "sources": len(set(r["source_id"] for r in rows)),
           "empty": grp(lambda t: t == 0),
           "occupied": grp(lambda t: t != 0),
           "positive": grp(lambda t: t > 0),
           "negative": grp(lambda t: t < 0)}
    out["empty"]["to_occupied"] = sum(p != 0 for t, p, i in cells if t == 0)
    out["per_point_acc"] = sum(p == t for t, p, i in cells) / len(cells)
    for h in (1, 2, 3):
        out[f"h{h}"] = grp(lambda t, h=h: abs(t) == h)
    out["h4plus"] = grp(lambda t: abs(t) >= 4)
    for par in (0, 1):
        c = [x for x in cells if x[2] % 2 == par and x[0] != 0]
        out[f"occupied_point_parity{par}"] = {
            "n": len(c), "acc": (sum(p == t for t, p, i in c) / len(c)) if c else None}
    # Checker-count balance on points + borne-off sink (indices 26,27)
    def cnt(rows, key, sign):
        return float(np.mean([sum(x for x in r[key][:24] if sign * x > 0) * sign
                              for r in rows])) if rows else None
    out["mean_truth_pos_on_points"] = cnt(rows, "truth", 1)
    out["mean_pred_pos_on_points"] = cnt(rows, "pred", 1)
    out["mean_truth_neg_on_points"] = cnt(rows, "truth", -1)
    out["mean_pred_neg_on_points"] = cnt(rows, "pred", -1)
    out["mean_pred_borne_pos_idx26"] = float(np.mean([r["pred"][26] for r in rows])) if rows else None
    out["mean_pred_borne_neg_idx27"] = float(np.mean([r["pred"][27] for r in rows])) if rows else None
    out["mean_truth_borne_pos_idx26"] = float(np.mean([r["truth"][26] for r in rows])) if rows else None
    out["mean_truth_borne_neg_idx27"] = float(np.mean([r["truth"][27] for r in rows])) if rows else None
    return out

def spearman(xs, ys):
    def rank(v):
        order = sorted(range(len(v)), key=lambda i: v[i]); r = [0]*len(v)
        for k, i in enumerate(order): r[i] = k
        return r
    rx, ry = rank(xs), rank(ys); n = len(xs)
    mx, my = np.mean(rx), np.mean(ry)
    num = sum((a-mx)*(b-my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a-mx)**2 for a in rx) * sum((b-my)**2 for b in ry))
    return float(num/den) if den else None

def main():
    # Color metadata: canonical labels (read-only) + sign evidence iter15-19
    canon = load_jsonl(os.path.expanduser(
        "~/workspace/goals/backgammon-mastermind-board-scanner/"
        "hidden_files/real-eval-labels.jsonl"))
    colors = {}
    for r in canon:
        if r.get("status") == "labeled":
            colors[r["source_id"]] = (r.get("positive_color"), r.get("negative_color"))
    sign = {}
    for it in range(15, 20):
        p = os.path.join(ROOT, f"iter{it}-data", f"sign-evidence-iter{it}.json")
        if os.path.exists(p):
            d = json.load(open(p))
            for sid, s in d["sources"].items():
                sign[sid] = {"pos_y": s["positive"]["median_y709"],
                             "neg_y": s["negative"]["median_y709"],
                             "gap": s["median_gap_y709"],
                             "pos_rgb": s["positive"]["median_rgb"],
                             "neg_rgb": s["negative"]["median_rgb"], "iter": it}
    res = {"note": "descriptive re-aggregation of existing v14 per-frame "
                   "files; no new real scoring, no selection",
           "japan_sign_ambiguous_source": JAPAN}

    # Iter19 per source, manual + auto
    for corner in ("manual", "auto"):
        rows = load_jsonl(os.path.join(
            ROOT, "iter19-data",
            f"per-frame-v14-bardp-{corner}-pristine-iter19.jsonl"))
        res[f"iter19_{corner}_overall"] = tax(rows)
        res[f"iter19_{corner}_by_source"] = {
            sid: {**tax([r for r in rows if r["source_id"] == sid]),
                  "pair": colors.get(sid), "sign": sign.get(sid)}
            for sid in sorted(set(r["source_id"] for r in rows))}

    # Pooled iter15-19 pristine first-eval (each source once), manual + auto
    for corner in ("manual", "auto"):
        rows = []
        for it in range(15, 20):
            rows += load_jsonl(os.path.join(
                ROOT, f"iter{it}-data",
                f"per-frame-v14-bardp-{corner}-pristine-iter{it}.jsonl"))
        res[f"pristine15_19_{corner}_overall"] = tax(rows)
        res[f"pristine15_19_{corner}_overall_excl_japan"] = tax(
            [r for r in rows if r["source_id"] != JAPAN])
        by_pair = collections.defaultdict(list)
        for r in rows: by_pair[colors.get(r["source_id"])].append(r)
        res[f"pristine15_19_{corner}_by_pair"] = {
            f"{k[0]} vs {k[1]}": tax(v) for k, v in
            sorted(by_pair.items(), key=lambda kv: -len(kv[1]))}
        if corner == "manual":
            per_src = []
            for sid in sorted(set(r["source_id"] for r in rows)):
                t = tax([r for r in rows if r["source_id"] == sid])
                per_src.append({"source": sid, "pair": colors.get(sid),
                                "sign": sign.get(sid), **t})
            res["pristine15_19_manual_by_source"] = per_src
            ok = [s for s in per_src if s["sign"] and s["source"] != JAPAN]
            res["luminance_correlations_manual_excl_japan"] = {
                "n_sources": len(ok),
                "pos_y_vs_pos_acc": spearman([s["sign"]["pos_y"] for s in ok],
                                             [s["positive"]["acc"] for s in ok]),
                "pos_y_vs_occupied_acc": spearman([s["sign"]["pos_y"] for s in ok],
                                                  [s["occupied"]["acc"] for s in ok]),
                "gap_vs_occupied_acc": spearman([s["sign"]["gap"] for s in ok],
                                                [s["occupied"]["acc"] for s in ok]),
                "neg_y_vs_neg_acc": spearman([s["sign"]["neg_y"] for s in ok],
                                             [s["negative"]["acc"] for s in ok]),
                "min_pos_y_vs_occupied_acc": spearman(
                    [min(s["sign"]["pos_y"], 255-s["sign"]["neg_y"]) for s in ok],
                    [s["occupied"]["acc"] for s in ok])}
            # Positive luminance bands
            bands = [(0, 130), (130, 180), (180, 255)]
            res["pos_y_bands_manual_excl_japan"] = {}
            src_rows = {s["source"]: [r for r in rows if r["source_id"] == s["source"]]
                        for s in ok}
            for lo, hi in bands:
                sel = [r for s in ok if lo <= s["sign"]["pos_y"] < hi
                       for r in src_rows[s["source"]]]
                res["pos_y_bands_manual_excl_japan"][f"{lo}-{hi}"] = tax(sel)

    # all221 descriptive by pair (existing iter14 v14 files)
    for corner in ("manual", "auto"):
        rows = load_jsonl(os.path.join(
            ROOT, "iter14-combined", f"per-frame-v14-bardp-{corner}-221.jsonl"))
        res[f"all221_{corner}_overall"] = tax(rows)
        by_pair = collections.defaultdict(list)
        for r in rows: by_pair[colors.get(r["source_id"])].append(r)
        res[f"all221_{corner}_by_pair"] = {
            f"{k[0]} vs {k[1]}": tax(v) for k, v in
            sorted(by_pair.items(), key=lambda kv: -len(kv[1]))}

    # ---- Synthetic sweep, standalone iter18 renderer + frozen v14 ----
    sys.path.insert(0, os.path.join(ROOT, "iter18-renderer"))
    sys.path.insert(0, os.path.join(ROOT, "iter18-renderer", "sim-prototype-v18"))
    import prototype_v18 as P
    import bar_dp
    from inference_v18 import forward, PARAM_KEYS, apply_temperature
    with np.load(os.path.join(ROOT, "iter14-train",
                              "model_v14_candidateG36e1a10.npz")) as z:
        point = {k: z["point_" + k].astype(np.float32) for k in PARAM_KEYS}
        bar = {k: z["bar_" + k].astype(np.float32) for k in PARAM_KEYS}

    def evaluate(feats, labels):
        probs = np.empty((len(feats), 28, 17), dtype=np.float32)
        flat = feats.reshape(-1, P.FEAT_DIM); out = np.empty((len(flat), 17), np.float32)
        for s in range(0, len(flat), 4096):
            out[s:s+4096] = forward(point, flat[s:s+4096])
        probs[:] = out.reshape(len(feats), 28, 17)
        bf = feats[:, 24:26].reshape(-1, P.FEAT_DIM)
        bo = np.empty((len(bf), 17), np.float32)
        for s in range(0, len(bf), 4096):
            bo[s:s+4096] = forward(bar, bf[s:s+4096])
        probs[:, 24:26] = bo.reshape(len(feats), 2, 17).mean(axis=1, keepdims=True)
        probs = apply_temperature(probs.reshape(-1, 17)).reshape(probs.shape)
        raw = probs.argmax(axis=2) - 8
        dp = bar_dp.decode_batch(probs, bar_dp.CANDIDATE_CONFIG)
        def rows_of(pred):
            return [{"source_id": "syn", "truth": [int(x) for x in labels[i]],
                     "pred": [int(x) for x in pred[i]]} for i in range(len(labels))]
        return {"dp": tax(rows_of(dp)), "raw_argmax": tax(rows_of(raw))}

    def scale_to_y(rgb, target_y):
        y = 0.2126*rgb[0] + 0.7152*rgb[1] + 0.0722*rgb[2]
        f = target_y / y
        return tuple(int(min(255, round(c*f))) for c in rgb)

    BLUE_GRAY = (85, 119, 141)   # iter19 sign-evidence median RGB
    BLACK = (40, 40, 42)
    cells = {}
    # theme: field, point_a, point_b, frame, pos, neg, table
    for y in (85, 100, 113, 130, 150, 180, 220):
        pos = scale_to_y(BLUE_GRAY, y)
        cells[f"whitefield_blueblackpts_posY{y}"] = (
            (242, 242, 240), (70, 110, 165), (30, 30, 34), (60, 60, 64),
            pos, BLACK, (110, 100, 90))
        cells[f"navyfield_whitebluepts_posY{y}"] = (
            (28, 38, 92), (240, 240, 236), (70, 110, 165), (20, 24, 52),
            pos, BLACK, (70, 64, 58))
    cells["whitefield_redcreampts_posY113_pointmatch_ablation"] = (
        (242, 242, 240), (190, 40, 40), (242, 232, 200), (60, 60, 64),
        scale_to_y(BLUE_GRAY, 113), BLACK, (110, 100, 90))
    cells["whitefield_blueblackpts_neutralgrayY113_hue_ablation"] = (
        (242, 242, 240), (70, 110, 165), (30, 30, 34), (60, 60, 64),
        (113, 113, 113), BLACK, (110, 100, 90))
    cells["whitefield_blueblackpts_white_vs_black_control"] = (
        (242, 242, 240), (70, 110, 165), (30, 30, 34), (60, 60, 64),
        (242, 242, 238), BLACK, (110, 100, 90))
    cells["whitefield_blueblackpts_posY113_negY70"] = (
        (242, 242, 240), (70, 110, 165), (30, 30, 34), (60, 60, 64),
        scale_to_y(BLUE_GRAY, 113), (70, 70, 72), (110, 100, 90))

    syn = {}
    for ci, (name, theme) in enumerate(cells.items()):
        for slice_name in ("clean", "train"):
            feats, labels, _, _ = P.make_dataset(
                120, seed=20201220 + 1000*ci, themes=[theme],
                slice_name=slice_name, variants=("id",), workers=2)
            syn[f"{name}|{slice_name}"] = {"theme": theme,
                                           **evaluate(feats, labels)}
            d = syn[f"{name}|{slice_name}"]["dp"]
            print(name, slice_name, "occ %.3f pos %.3f neg %.3f o2e %.3f "
                  "flip %.3f empty %.3f" % (
                      d["occupied"]["acc"], d["positive"]["acc"],
                      d["negative"]["acc"],
                      d["occupied"]["to_empty"] / d["occupied"]["n"],
                      d["occupied"]["flip"] / d["occupied"]["n"],
                      d["empty"]["acc"]), flush=True)
    res["synthetic_sweep"] = syn
    with open(os.path.join(HERE, "metrics-diagnosis-iter20.json"), "w") as f:
        json.dump(res, f, indent=1, default=str)
    print("wrote metrics-diagnosis-iter20.json")

if __name__ == "__main__":
    main()
