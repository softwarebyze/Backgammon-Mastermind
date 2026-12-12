#!/usr/bin/env python3
"""Re-label pseudo frames with an ensemble of reader checkpoints.

Distilling from the iteration-11 teacher capped the student at the teacher's
own ceiling, which is blind to red/burgundy checkers on red points. An ensemble
of readers trained with red-heavy synthetic themes reads those points better, so
we use it as the teacher instead: same frame selection as `make_pseudo.py`,
averaged per-point probabilities, hard counts from the ensemble argmax.

    python scripts/board-vision/reader/relabel_ensemble.py \
        --models reader-v7 reader-v12-red-gentle --out data/board-vision/distill-ens

Writes pseudo.jsonl and pseudo-probs.npz, which `finetune.py --distill-root`
consumes. Broadcast pixels stay local.
"""
import argparse
import json
import os

import numpy as np
import torch
import torch.nn.functional as F

from dataset import _to_tensors
from geometry import warp_field
from model import RegionReader

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
DATA = os.path.join(REPO, "data", "board-vision")
MODELS = os.path.join(DATA, "models")


def load(path, device):
    ckpt = torch.load(path, map_location=device)
    cfg = ckpt.get("config", {})
    model = RegionReader(width=cfg.get("width", 64), bands=cfg.get("bands", 6),
                         hidden=cfg.get("hidden", 128)).to(device)
    model.load_state_dict(ckpt["model"])
    model.eval()
    return model


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", required=True)
    ap.add_argument("--distill-root", default=os.path.join(DATA, "distill"))
    ap.add_argument("--out", default=os.path.join(DATA, "distill-ens"))
    ap.add_argument("--device", default="cpu")
    args = ap.parse_args()

    device = torch.device(args.device)
    models = [load(os.path.join(MODELS, m + ".pt"), device) for m in args.models]
    rows = [json.loads(line) for line in open(os.path.join(args.distill_root, "pseudo.jsonl"))
            if line.strip()]

    out_rows = []
    probs_out = []
    for i, row in enumerate(rows):
        x, *_ = _to_tensors(row, warp_field(row["image"], row["corners"]))
        with torch.no_grad():
            outs = [m(x.unsqueeze(0).to(device)) for m in models]
        logits = torch.stack([F.log_softmax(o[0], -1) for o in outs]).mean(0)
        bars = torch.stack([F.log_softmax(o[1], -1) for o in outs]).mean(0)
        p31 = logits.exp()[0].cpu().numpy()
        points = (p31.argmax(-1) - 15).tolist()
        bar = bars.argmax(-1)[0].cpu().tolist()
        probs_out.append(p31.astype(np.float16))
        conf = p31.max(-1).mean()
        out = dict(row)
        out.update({"points": [int(v) for v in points],
                    "bar": {"positive": int(bar[0]), "negative": int(bar[1])},
                    "confidence": round(float(conf), 4),
                    "models": list(args.models)})
        out_rows.append(out)
        if (i + 1) % 50 == 0:
            print(f"{i + 1}/{len(rows)}", flush=True)

    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "pseudo.jsonl"), "w") as f:
        for r in out_rows:
            f.write(json.dumps(r) + "\n")
    np.savez_compressed(os.path.join(args.out, "pseudo-probs.npz"),
                        probs=np.stack(probs_out))
    print(f"relabeled {len(out_rows)} -> {args.out}", flush=True)


if __name__ == "__main__":
    main()
