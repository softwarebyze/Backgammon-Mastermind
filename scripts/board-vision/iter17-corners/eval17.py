#!/usr/bin/env python3
"""Iter17 evaluation, frozen order.

--phase dev: predict dev, select T on dev only, freeze
gate-config-iter17.json. Run before held-out generation.
--phase heldout: load frozen gate, predict fresh held-out and
the real development-set check-only n=20 (iter11 labels, flagged
development-set, never tuned on), write metrics and per-scene.
No em dashes.
"""
import argparse
import json
import os
import sys

import numpy as np
import torch
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
import sim16  # noqa: E402
from common17 import load_proposer, predict_native, rectify, geom_features  # noqa: E402
from verifier17 import Verifier  # noqa: E402
from gate17 import select_gate, gated  # noqa: E402
from model16 import corner_err  # noqa: E402

torch.set_num_threads(2)


def load_verifier():
    model = Verifier()
    ckpt = torch.load(os.path.join(HERE, "verifier-iter17-best.pt"),
                      map_location="cpu", weights_only=False)
    model.load_state_dict(ckpt["state_dict"])
    model.eval()
    return model, ckpt


def verifier_probs(model, imgs, feats):
    out = []
    with torch.no_grad():
        for i in range(0, len(feats), 128):
            batch = np.asarray(imgs[i:i + 128]).astype(np.float32) / 255.0
            x = torch.from_numpy(batch).permute(0, 3, 1, 2)
            logit = model(x, torch.from_numpy(np.asarray(feats[i:i + 128])))
            out.extend(torch.sigmoid(logit).numpy().tolist())
    return out


def load_split(model, split):
    imgs = np.load(os.path.join(HERE, f"rect-{split}-images.npy"),
                   mmap_mode="r")
    feats = np.load(os.path.join(HERE, f"rect-{split}-feats.npy"))
    metas = [json.loads(l) for l in
             open(os.path.join(HERE, f"rect-{split}-meta.jsonl"))]
    probs = verifier_probs(model, imgs, feats)
    return [dict(m, verifier=float(p)) for m, p in zip(metas, probs)]


def summarize(recs, t):
    by = {}
    for r in recs:
        by.setdefault(r["variant"], []).append(r)
    out = {}
    for variant, rs in sorted(by.items()):
        pos = [r for r in rs if r["err_eq"] is not None]
        acc = [r for r in rs if gated(r, t)]
        acc_pos = [r for r in acc if r["err_eq"] is not None]
        out[variant] = dict(
            n=len(rs),
            ungated_mean_eq=round(float(np.mean(
                [r["err_eq"] for r in pos])), 1) if pos else None,
            ungated_median_eq=round(float(np.median(
                [r["err_eq"] for r in pos])), 1) if pos else None,
            ungated_cat=sum(1 for r in pos if r["err_eq"] > 100)
            if pos else None,
            ungated_within50=sum(1 for r in pos if r["err_eq"] < 50)
            if pos else None,
            accept=len(acc),
            accepted_mean_eq=round(float(np.mean(
                [r["err_eq"] for r in acc_pos])), 1) if acc_pos else None,
            accepted_cat=sum(1 for r in acc_pos if r["err_eq"] > 100),
            verifier_median=round(float(np.median(
                [r["verifier"] for r in rs])), 4))
    return out


def pooled(recs, variants, t):
    rs = [r for r in recs if r["variant"] in variants]
    pos = [r for r in rs if r["err_eq"] is not None]
    acc = [r for r in rs if gated(r, t)]
    acc_pos = [r for r in acc if r["err_eq"] is not None]
    return dict(
        n=len(rs),
        ungated_mean_eq=round(float(np.mean(
            [r["err_eq"] for r in pos])), 1) if pos else None,
        ungated_median_eq=round(float(np.median(
            [r["err_eq"] for r in pos])), 1) if pos else None,
        ungated_cat=f"{sum(1 for r in pos if r['err_eq'] > 100)}/{len(pos)}"
        if pos else None,
        ungated_within50=f"{sum(1 for r in pos if r['err_eq'] < 50)}/{len(pos)}"
        if pos else None,
        accept=f"{len(acc)}/{len(rs)}",
        accept_rate=round(len(acc) / max(len(rs), 1), 3),
        accepted_mean_eq=round(float(np.mean(
            [r["err_eq"] for r in acc_pos])), 1) if acc_pos else None,
        accepted_cat=sum(1 for r in acc_pos if r["err_eq"] > 100),
        harm_accepts=sum(1 for r in acc if r["err_eq"] is None))


def real_check(proposer, verifier):
    rows = [json.loads(l) for l in open(os.path.join(
        ROOT, "iter11-corners", "corner-labels-iter11.jsonl"))]
    rows = [r for r in rows if r.get("set") == "iter11_new"]
    arrs = [np.asarray(Image.open(r["frame_path"]).convert("RGB"))
            for r in rows]
    preds = predict_native(proposer, arrs)
    crops = np.stack([rectify(a, p["quad"])
                      for a, p in zip(arrs, preds)])
    feats = np.stack([geom_features(p["quad"], p["size"][0],
                                    p["size"][1]) for p in preds])
    probs = verifier_probs(verifier, crops, feats)
    recs = []
    for r, arr, p, prob in zip(rows, arrs, preds, probs):
        truth = [[float(x), float(y)] for x, y in r["board_corners_px"]]
        err = corner_err(p["quad"], truth)
        p_meta = dict(p)
        p_meta["proposer_presence"] = p_meta.pop("presence")
        recs.append(dict(
            variant=f"real_{r['mode']}", source_id=r["source_id"],
            seed=None, presence=1, err_eq=float(
                err * 704.0 / max(arr.shape[:2])),
            verifier=float(prob), **p_meta))
    return recs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True,
                    choices=["dev", "heldout"])
    args = ap.parse_args()
    verifier, ckpt = load_verifier()
    print("verifier checkpoint epoch", ckpt.get("epoch"),
          ckpt.get("dev"), flush=True)
    if args.phase == "dev":
        dev = load_split(verifier, "dev")
        t, info = select_gate(dev)
        cfg = dict(verifier_t=t, selection="dev only",
                   checkpoint_epoch=ckpt.get("epoch"), **info)
        with open(os.path.join(HERE, "gate-config-iter17.json"),
                  "w") as f:
            json.dump(cfg, f, indent=1)
        print("frozen gate", json.dumps(cfg), flush=True)
        print(json.dumps(dict(
            dev_target_pooled=pooled(dev, sim16.TARGET, t),
            dev_harm_pooled=pooled(dev, sim16.HARM, t)), indent=1))
        return
    cfg = json.load(open(os.path.join(HERE, "gate-config-iter17.json")))
    t = cfg["verifier_t"]
    print("frozen gate", cfg, flush=True)
    dev = load_split(verifier, "dev")
    held = load_split(verifier, "heldout")
    proposer = load_proposer()
    real = real_check(proposer, verifier)
    metrics = dict(
        gate=cfg,
        dev_by_variant=summarize(dev, t),
        dev_target_pooled=pooled(dev, sim16.TARGET, t),
        dev_harm_pooled=pooled(dev, sim16.HARM, t),
        heldout_by_variant=summarize(held, t),
        heldout_target_pooled=pooled(held, sim16.TARGET, t),
        heldout_control_pooled=pooled(held, sim16.CONTROL, t),
        heldout_harm_pooled=pooled(held, sim16.HARM, t),
        real_devset_checkonly_by_variant=summarize(real, t),
        real_devset_checkonly_pooled=pooled(
            real, tuple(sorted({r["variant"] for r in real})), t),
    )
    with open(os.path.join(HERE, "metrics-corners-iter17.json"),
              "w") as f:
        json.dump(metrics, f, indent=1)
    with open(os.path.join(HERE, "per-scene-iter17.jsonl"), "w") as f:
        for name, recs in (("dev", dev), ("heldout", held),
                           ("real_devset", real)):
            for r in recs:
                f.write(json.dumps(dict(r, split=name)) + "\n")
    print(json.dumps({k: metrics[k] for k in (
        "heldout_target_pooled", "heldout_control_pooled",
        "heldout_harm_pooled", "real_devset_checkonly_pooled")},
        indent=1))


if __name__ == "__main__":
    main()
