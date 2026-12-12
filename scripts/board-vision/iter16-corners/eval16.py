#!/usr/bin/env python3
"""Iter16 evaluation.

Order, frozen by preregistration: predict dev split, select gate
thresholds on dev only, write gate-config-iter16.json, then predict
held-out sim, cross-renderer held-out (iter9 renderer with iter14
variant quads at fresh indices 400+, plus iter9 portrait and
fisheye-distorted sideon), and finally a check-only development-set
real slice (iter11 corner-labeled n=20, used in iter11 to iter14,
never tuned on here). Pristine32 and new sources untouched.
No em dashes.
"""
import importlib.util
import json
import os
import sys

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "iter9-corners"))
sys.path.insert(0, os.path.join(ROOT, "iter12-corners"))
import sim16  # noqa: E402
from model16 import QuadNet, extract_peaks, order_quad, geometry_ok, corner_err  # noqa: E402

torch.set_num_threads(4)


def predict(model, arrs):
    """arrs: list of RGB arrays any size. Returns list of dicts with
    presence prob, peak scores, quad in original coords, geometry ok."""
    out = []
    lbs, metas = [], []
    for arr in arrs:
        H, W = arr.shape[:2]
        lb, scale, ox, oy = sim16.letterbox(arr, 160)
        lbs.append(lb)
        metas.append((W, H, scale, ox, oy))
    with torch.no_grad():
        for i in range(0, len(lbs), 64):
            batch = np.stack(lbs[i:i + 64]).astype(np.float32) / 255.0
            x = torch.from_numpy(batch).permute(0, 3, 1, 2)
            x = torch.nn.functional.interpolate(
                x, size=96, mode="bilinear", align_corners=False)
            heat, pres = model(x)
            heat = heat.numpy()
            pres = torch.sigmoid(pres).numpy()
            for j in range(len(batch)):
                W, H, scale, ox, oy = metas[i + j]
                peaks = extract_peaks(heat[j])
                pred_lb = order_quad([(p[0], p[1]) for p in peaks])
                quad = [[float((px - ox) / scale), float((py - oy) / scale)]
                        for px, py in pred_lb]
                out.append(dict(
                    presence=float(pres[j]),
                    peak_min=float(min(p[2] for p in peaks)),
                    peak_mean=float(np.mean([p[2] for p in peaks])),
                    quad=quad, size=[int(W), int(H)],
                    geometry_ok=bool(geometry_ok(quad, W, H))))
    return out


def annotate(preds, truths):
    recs = []
    for p, t in zip(preds, truths):
        r = dict(p)
        r.update(t)
        if t.get("quad_truth") is not None:
            err = corner_err(p["quad"], t["quad_truth"])
            r["err_px"] = float(err)
            r["err_eq"] = float(err * 704.0 / max(p["size"]))
        else:
            r["err_px"] = None
            r["err_eq"] = None
        recs.append(r)
    return recs


def gated(rec, cfg):
    return bool(rec["presence"] >= cfg["presence_t"]
                and rec["peak_min"] >= cfg["peak_t"]
                and rec["geometry_ok"])


def summarize(recs, cfg):
    by = {}
    for r in recs:
        by.setdefault(r["variant"], []).append(r)
    out = {}
    for variant, rs in sorted(by.items()):
        pos = [r for r in rs if r["err_eq"] is not None]
        acc = [r for r in rs if gated(r, cfg)]
        acc_pos = [r for r in acc if r["err_eq"] is not None]
        out[variant] = dict(
            n=len(rs),
            ungated_mean_eq=round(float(np.mean([r["err_eq"] for r in pos])), 1) if pos else None,
            ungated_median_eq=round(float(np.median([r["err_eq"] for r in pos])), 1) if pos else None,
            ungated_cat=sum(1 for r in pos if r["err_eq"] > 100) if pos else None,
            ungated_within50=sum(1 for r in pos if r["err_eq"] < 50) if pos else None,
            accept=len(acc),
            accepted_mean_eq=round(float(np.mean([r["err_eq"] for r in acc_pos])), 1) if acc_pos else None,
            accepted_cat=sum(1 for r in acc_pos if r["err_eq"] > 100),
            harm_accepts=len(acc) if not pos else 0)
    return out


def pooled(recs, variants, cfg):
    rs = [r for r in recs if r["variant"] in variants]
    pos = [r for r in rs if r["err_eq"] is not None]
    acc = [r for r in rs if gated(r, cfg)]
    acc_pos = [r for r in acc if r["err_eq"] is not None]
    return dict(
        n=len(rs),
        ungated_mean_eq=round(float(np.mean([r["err_eq"] for r in pos])), 1) if pos else None,
        ungated_median_eq=round(float(np.median([r["err_eq"] for r in pos])), 1) if pos else None,
        ungated_cat=f"{sum(1 for r in pos if r['err_eq'] > 100)}/{len(pos)}" if pos else None,
        ungated_within50=f"{sum(1 for r in pos if r['err_eq'] < 50)}/{len(pos)}" if pos else None,
        accept=f"{len(acc)}/{len(rs)}",
        accepted_mean_eq=round(float(np.mean([r["err_eq"] for r in acc_pos])), 1) if acc_pos else None,
        accepted_cat=sum(1 for r in acc_pos if r["err_eq"] > 100),
        harm_accepts=sum(1 for r in acc if r["err_eq"] is None))


def select_gate(dev_recs):
    """Dev only. Objective: zero harm accepts and zero accepted
    catastrophic first, then highest target accept rate, then
    lowest accepted mean error."""
    best = None
    for pt in (0.3, 0.5, 0.7, 0.85, 0.92, 0.96, 0.98, 0.99, 0.995, 0.998, 0.9995):
        for kt in (0.1, 0.25, 0.4, 0.55, 0.7, 0.82, 0.9, 0.95):
            cfg = dict(presence_t=pt, peak_t=kt)
            harm_acc = sum(1 for r in dev_recs
                           if r["variant"] in sim16.HARM and gated(r, cfg))
            acc_cat = sum(1 for r in dev_recs
                          if r["err_eq"] is not None and r["err_eq"] > 100
                          and gated(r, cfg))
            target = [r for r in dev_recs if r["variant"] in sim16.TARGET]
            acc = [r for r in target if gated(r, cfg)]
            acc_rate = len(acc) / max(len(target), 1)
            acc_mean = (float(np.mean([r["err_eq"] for r in acc]))
                        if acc else 999.0)
            key = (harm_acc + acc_cat, -acc_rate, acc_mean)
            if best is None or key < best[0]:
                best = (key, cfg, dict(dev_harm_accepts=harm_acc,
                                       dev_accepted_cat=acc_cat,
                                       dev_target_accept_rate=round(acc_rate, 3),
                                       dev_accepted_mean_eq=round(acc_mean, 1)))
    return best[1], best[2]


def load_sim_split(model, split):
    imgs = np.load(os.path.join(HERE, f"data-{split}-images.npy"),
                   mmap_mode="r")
    metas = [json.loads(l) for l in
             open(os.path.join(HERE, f"data-{split}-meta.jsonl"))]
    # Images are already letterboxed; predict() letterboxes again,
    # which is identity at 160 square, but quad would be in
    # letterbox coords. Instead run the net directly here.
    preds = []
    with torch.no_grad():
        for i in range(0, len(metas), 64):
            batch = np.asarray(imgs[i:i + 64]).astype(np.float32) / 255.0
            x = torch.from_numpy(batch).permute(0, 3, 1, 2)
            x = torch.nn.functional.interpolate(
                x, size=96, mode="bilinear", align_corners=False)
            heat, pres = model(x)
            heat = heat.numpy()
            pres = torch.sigmoid(pres).numpy()
            for j, m in enumerate(metas[i:i + 64]):
                peaks = extract_peaks(heat[j])
                pred_lb = order_quad([(p[0], p[1]) for p in peaks])
                scale, (ox, oy) = m["scale"], m["offset"]
                W, H = m["size"]
                quad = [[float((px - ox) / scale), float((py - oy) / scale)]
                        for px, py in pred_lb]
                preds.append(dict(
                    presence=float(pres[j]),
                    peak_min=float(min(p[2] for p in peaks)),
                    peak_mean=float(np.mean([p[2] for p in peaks])),
                    quad=quad, size=[W, H],
                    geometry_ok=bool(geometry_ok(quad, W, H))))
    truths = [dict(variant=m["variant"], seed=m["seed"],
                   quad_truth=m["quad"]) for m in metas]
    return annotate(preds, truths)


def cross_renderer(model):
    spec = importlib.util.spec_from_file_location(
        "gen14", os.path.join(ROOT, "iter14-corners",
                              "gen_candidates_iter14.py"))
    gen14 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gen14)
    arrs, truths = [], []
    for variant in gen14.VARIANTS:
        for idx in range(400, 416):
            arr, quad, (W, H), seed, params = gen14.render_sim(
                variant, "heldout", idx)
            arrs.append(arr)
            truths.append(dict(variant=f"cross_{variant}", seed=int(seed),
                               quad_truth=[[float(x), float(y)]
                                           for x, y in quad]))
    import sim_corners
    for idx in range(32):
        rng = np.random.default_rng(3950000 + idx)
        arr, quad, mode, (W, H) = sim_corners.render_scene(
            rng, mode="portrait_endon")
        arrs.append(arr)
        truths.append(dict(variant="cross_portrait", seed=3950000 + idx,
                           quad_truth=[[float(x), float(y)] for x, y in quad]))
    for idx in range(32):
        rng = np.random.default_rng(3960000 + idx)
        arr, quad, mode, (W, H) = sim_corners.render_scene(
            rng, mode="landscape_sideon")
        k = float(rng.uniform(0.3, 0.65))
        arr, quad = sim16.fisheye(arr, quad, k)
        arrs.append(arr)
        truths.append(dict(variant="cross_fisheye", seed=3960000 + idx,
                           quad_truth=[[float(x), float(y)] for x, y in quad]))
    return annotate(predict(model, arrs), truths)


def real_check(model):
    from PIL import Image
    rows = [json.loads(l) for l in open(os.path.join(
        ROOT, "iter11-corners", "corner-labels-iter11.jsonl"))]
    rows = [r for r in rows if r.get("set") == "iter11_new"]
    arrs, truths = [], []
    for r in rows:
        arrs.append(np.asarray(Image.open(r["frame_path"]).convert("RGB")))
        truths.append(dict(variant=f"real_{r['mode']}",
                           source_id=r["source_id"],
                           quad_truth=[[float(x), float(y)]
                                       for x, y in r["board_corners_px"]]))
    return annotate(predict(model, arrs), truths)


def main():
    model = QuadNet()
    ckpt = torch.load(os.path.join(HERE, "model-iter16-best.pt"),
                      map_location="cpu", weights_only=False)
    model.load_state_dict(ckpt["state_dict"])
    model.eval()
    print("checkpoint epoch", ckpt.get("epoch"), ckpt.get("dev"))

    dev = load_sim_split(model, "dev")
    cfg, dev_sel = select_gate(dev)
    cfg_full = dict(cfg, selection="dev only", **dev_sel)
    with open(os.path.join(HERE, "gate-config-iter16.json"), "w") as f:
        json.dump(cfg_full, f, indent=1)
    print("frozen gate", cfg_full, flush=True)

    held = load_sim_split(model, "heldout")
    cross = cross_renderer(model)
    real = real_check(model)

    cross_diag_club_sideon = ("cross_diag15", "cross_diag28", "cross_diag42",
                              "cross_diag_small", "cross_club_persp",
                              "cross_sideon")
    metrics = dict(
        gate=cfg_full,
        checkpoint_epoch=ckpt.get("epoch"),
        dev_by_variant=summarize(dev, cfg),
        dev_target_pooled=pooled(dev, sim16.TARGET, cfg),
        dev_harm_pooled=pooled(dev, sim16.HARM, cfg),
        heldout_by_variant=summarize(held, cfg),
        heldout_target_pooled=pooled(held, sim16.TARGET, cfg),
        heldout_control_pooled=pooled(held, sim16.CONTROL, cfg),
        heldout_harm_pooled=pooled(held, sim16.HARM, cfg),
        cross_by_variant=summarize(cross, cfg),
        cross_diag_club_sideon_pooled=pooled(cross, cross_diag_club_sideon, cfg),
        cross_harm_pooled=pooled(cross, ("cross_endon", "cross_lowangle"), cfg),
        cross_portrait_fisheye_pooled=pooled(
            cross, ("cross_portrait", "cross_fisheye"), cfg),
        real_devset_checkonly_by_variant=summarize(real, cfg),
        real_devset_checkonly_pooled=pooled(
            real, tuple(sorted({r["variant"] for r in real})), cfg),
    )
    with open(os.path.join(HERE, "metrics-corners-iter16.json"), "w") as f:
        json.dump(metrics, f, indent=1)
    with open(os.path.join(HERE, "per-scene-iter16.jsonl"), "w") as f:
        for name, recs in (("dev", dev), ("heldout", held),
                           ("cross", cross), ("real_devset", real)):
            for r in recs:
                f.write(json.dumps(dict(split=name, **r)) + "\n")
    print(json.dumps({k: metrics[k] for k in (
        "heldout_target_pooled", "heldout_harm_pooled",
        "cross_diag_club_sideon_pooled", "cross_harm_pooled",
        "cross_portrait_fisheye_pooled",
        "real_devset_checkonly_pooled")}, indent=1))


if __name__ == "__main__":
    main()
