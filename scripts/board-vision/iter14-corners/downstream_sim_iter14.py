#!/usr/bin/env python3
"""Downstream diagonal sim, iter14 corners. No em dashes.

Embedded-board simulation frozen in PREREGISTRATION-corners-
iter14.md: labeled rectified boards from the iter13 prototype
renderer warped into diag28 and club_persp scenes, seeds 1600000+,
n=8 per variant. Frozen candidate pool and frozen gate (selected
on sim dev in select_gate_iter14.py) run per scene. Reader is
candidate v13 point B1e2a20 plus bar F2e2a275 plus bar DP plus
tau 0.55, mandatory review retained. The reader was trained on
this renderer family, so absolute numbers are inflated synthetic
numbers; only auto versus manual gaps are signal. Synthetic is
not real accuracy. Diagonal real frames have no position labels,
so no downstream real diagonal number is claimed.
"""
import importlib.util
import io
import json
import os
import sys
import tempfile
from multiprocessing import Pool

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
for sub in ("iter9-corners", "iter10-corners", "iter12-corners",
            "iter13-base", "iter6-corners", "iter3-eval",
            "iter13-train", "iter13-train/sim-prototype-v13"):
    sys.path.insert(0, os.path.join(ROOT, sub))
sys.path.insert(0, HERE)

import gen_candidates_iter14 as G  # noqa: E402
from gate_common_iter14 import apply_gate  # noqa: E402


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path))
    spec.loader.exec_module(mod)
    return mod


def render_embedded(variant, idx):
    import prototype_v13 as P
    seed = 1600000 + (0 if variant == "diag28" else 10000) + idx
    rng = np.random.default_rng(seed)
    themes = P.mixed_train_themes_v9()
    style = P.sample_style(rng, "test")
    board, labels = P.render_board(rng, themes, "clean", style=style)
    # Upscale board 2x for warp sharpness; field rect from style.
    board_im = Image.fromarray(board).resize((720, 540),
                                             Image.BILINEAR)
    fx0, fy0 = style["field_x0"] * 2, style["field_y0"] * 2
    fx1, fy1 = style["field_x1"] * 2, style["field_y1"] * 2
    field_src = [(fx0, fy0), (fx1, fy0), (fx1, fy1), (fx0, fy1)]
    W, H = 704, 512
    params = {}
    quad = G.make_quad(variant, "heldout", params)(rng, None, W, H)
    # Scene background: table bands and clutter.
    table = tuple(int(v) for v in rng.integers(70, 170, size=3))
    scene = Image.new("RGB", (W, H), table)
    d = ImageDraw.Draw(scene, "RGBA")
    for _ in range(int(rng.integers(4, 10))):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        w, h = rng.uniform(30, 220), rng.uniform(20, 150)
        col = tuple(int(v) for v in rng.integers(30, 230, size=3))
        d.rectangle([x, y, x + w, y + h], fill=col + (255,))
    # Warp board plane so field rect lands on target quad. PIL
    # PERSPECTIVE coeffs map output pixels to input pixels.
    import eval_real as E
    coeffs = E.perspective_coeffs(quad, field_src)
    warped = board_im.transform((W, H), Image.PERSPECTIVE, coeffs,
                                resample=Image.BILINEAR)
    mask = Image.new("L", (W, H), 0)
    # Board image extent in scene coords via inverse mapping of
    # board corners: solve with the same correspondence approach.
    board_corners_src = [(0, 0), (720, 0), (720, 540), (0, 540)]
    # Homography src->dst from field correspondence, applied to
    # board corners by linear solve on homogeneous coords.
    A = []
    for (x, y), (u, v) in zip(field_src, quad):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y, u])
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y, v])
    sol = np.linalg.solve(np.array(A, float)[:, :8],
                          np.array(A, float)[:, 8])
    hmat = np.array([[sol[0], sol[1], sol[2]],
                     [sol[3], sol[4], sol[5]],
                     [sol[6], sol[7], 1.0]])
    dst_corners = []
    for x, y in board_corners_src:
        p = hmat @ np.array([x, y, 1.0])
        dst_corners.append((float(p[0] / p[2]), float(p[1] / p[2])))
    ImageDraw.Draw(mask).polygon(dst_corners, fill=255)
    scene.paste(warped, (0, 0), mask)
    arr = np.asarray(scene).astype(np.float32)
    arr *= rng.uniform(0.82, 1.12)
    arr += rng.standard_normal(arr.shape).astype(np.float32) \
        * rng.uniform(0, 5)
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    if rng.random() < 0.5:
        arr = np.asarray(Image.fromarray(arr).filter(
            ImageFilter.GaussianBlur(radius=float(
                rng.uniform(0.4, 1.2)))))
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format="JPEG",
                              quality=int(rng.integers(55, 90)))
    buf.seek(0)
    arr = np.asarray(Image.open(buf).convert("RGB")).copy()
    return arr, quad, [int(v) for v in labels], seed, params


def read_with_corners(path, corners, model, harness, bar):
    arr = harness.warp_frame(path, corners)
    probs = harness.probs_to_label_space(model.predict_probs(arr), 1)
    dp, chosen = bar.decode_totals_dp_bar(probs,
                                          bar.CANDIDATE_CONFIG)
    q = np.asarray(probs[24], dtype=float)
    top2 = np.partition(q, -2)[-2:]
    margin = float(top2.max() - top2.min())
    decline = bool(min(chosen[:26]) < 0.6 or margin < 0.55)
    return [int(v) for v in dp], decline


def one(args):
    variant, idx, config = args
    harness = load("eval_real", os.path.join(
        ROOT, "iter3-eval", "eval_real.py"))
    bar = load("bar_dp", os.path.join(ROOT, "iter13-train",
                                      "bar_dp.py"))
    model = harness.StripModel(
        os.path.join(ROOT, "iter10-train", "sim-prototype-v10",
                     "inference_v10.py"),
        os.path.join(ROOT, "iter13-train",
                     "model_v13_candidateB1e2a20.npz"))
    arr, quad, truth, seed, params = render_embedded(variant, idx)
    pool = G.annotate(G.candidate_pool(arr), quad)
    sel = apply_gate(pool, config)
    base = next(c for c in pool if c["kind"] == "reranker"
                and c.get("rotation_deg") == 0)
    multirot = min([c for c in pool if c["kind"] == "reranker"],
                   key=lambda c: c["predicted_err_px"])
    quad_top = max(pool, key=lambda c: c.get("quad_score", -999))
    oracle = min(pool, key=lambda c: c["err_px"])
    methods = dict(
        manual_truth=quad,
        base_reranker=base["corners"],
        multirot_predicted_err=multirot["corners"],
        quad_top_ungated=quad_top["corners"],
        gated_route=(sel["corners"] if sel.get("accepted")
                     else quad),
        oracle_pool=oracle["corners"])
    fd, path = tempfile.mkstemp(suffix=".jpg")
    os.close(fd)
    try:
        Image.fromarray(arr).save(path, quality=92)
        reads = {}
        for name, corners in methods.items():
            pred, decline = read_with_corners(
                path, corners, model, harness, bar)
            reads[name] = dict(pred=pred, decline=decline)
    finally:
        os.remove(path)
    rec = dict(variant=variant, seed=seed, params=params,
               truth=truth,
               truth_quad=[[round(float(x), 1), round(float(y), 1)]
                           for x, y in quad],
               gate_accepted=bool(sel.get("accepted")),
               gate_err_px=sel.get("err_px"),
               gate_kind=sel.get("kind") or sel.get("init_kind"),
               base_err_px=base["err_px"],
               oracle_err_px=oracle["err_px"],
               reads=reads)
    print(variant, idx, "gate", rec["gate_accepted"],
          rec["gate_err_px"], "base_err", base["err_px"],
          flush=True)
    return rec


def stats(recs, method):
    if not recs:
        return dict(n=0)
    pred = np.array([r["reads"][method]["pred"] for r in recs])
    truth = np.array([r["truth"] for r in recs])
    exact = ~(pred[:, :26] != truth[:, :26]).any(axis=1)
    occ = truth[:, :24] != 0
    decline = np.array([r["reads"][method]["decline"]
                        for r in recs])
    return dict(
        n=len(recs), exact=f"{int(exact.sum())}/{len(recs)}",
        per_point=round(float((pred[:, :24]
                               == truth[:, :24]).mean()), 4),
        occupied_accuracy=round(float(
            (pred[:, :24][occ] == truth[:, :24][occ]).mean()), 4),
        empty_accuracy=round(float(
            (pred[:, :24][~occ] == 0).mean()), 4),
        mean_corrections=round(float(
            (pred[:, :26] != truth[:, :26]).sum(1).mean()), 2),
        decline_rate=round(float(decline.mean()), 3),
        confident_wrong=int(((~decline) & ~exact).sum()))


def main():
    frozen = json.load(open(os.path.join(HERE,
                                         "gate-config-iter14.json")))
    config = frozen["config"]
    jobs = [(v, i, config) for v in ("diag28", "club_persp")
            for i in range(8)]
    with Pool(3) as pool:
        recs = pool.map(one, jobs, chunksize=1)
    with open(os.path.join(HERE,
                           "per-scene-downstream-iter14.jsonl"),
              "w") as f:
        for rec in recs:
            f.write(json.dumps(rec) + "\n")
    methods = list(recs[0]["reads"].keys())
    out = dict(
        definition="embedded-board diagonal sim, reader v13 B1e2a20 "
                   "plus bar F2e2a275 plus bar DP plus tau 0.55; "
                   "reader trained on this renderer family, "
                   "absolute numbers inflated synthetic, auto "
                   "versus manual gap is the signal; gated route "
                   "uses accepted quad or manual truth quad on "
                   "decline, matching product routing",
        gate_config=config,
        gate_accepted=f"{sum(r['gate_accepted'] for r in recs)}"
                      f"/{len(recs)}",
        all={m: stats(recs, m) for m in methods},
        by_variant={v: {m: stats([r for r in recs
                                   if r["variant"] == v], m)
                        for m in methods}
                    for v in ("diag28", "club_persp")},
        gated_accepted_only={
            m: stats([r for r in recs if r["gate_accepted"]], m)
            for m in ("manual_truth", "gated_route",
                      "base_reranker")})
    with open(os.path.join(HERE,
                           "metrics-downstream-iter14.json"),
              "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
