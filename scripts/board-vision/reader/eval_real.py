#!/usr/bin/env python3
"""Score a whole-board reader checkpoint on the frozen pristine22 broadcast set.

Never train or tune on these frames. Compares against the iter11 baseline:
manual corners 2/22 exact, 80.1% per-point, 61.4% occupancy, 4.91 corrections.

    python scripts/board-vision/reader/eval_real.py --ckpt data/board-vision/models/reader-v1.pt
"""
import argparse
import json
import os

import torch
from torch.utils.data import DataLoader

import geometry as G
from dataset import PristineDataset, _to_tensors
from geometry import warp_field
from model import RegionReader


def build(cfg, ckpt):
    model = RegionReader(width=cfg["width"], bands=cfg["bands"], hidden=cfg["hidden"])
    model.load_state_dict(ckpt["model"])
    model.eval()
    return model


@torch.no_grad()
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", default=os.path.join(
        os.path.dirname(__file__), "..", "..", "..",
        "data", "board-vision", "models", "reader-v1.pt"))
    ap.add_argument("--manifest", default=os.path.join(
        os.path.dirname(__file__), "..", "datasets", "pristine22.jsonl"))
    ap.add_argument("--split", default="all", help="campaign tag or 'all'")
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--out", default=None)
    ap.add_argument("--tta", type=int, default=0,
                    help="average logits over +-N px corner shifts (0 = off)")
    args = ap.parse_args()

    ckpt = torch.load(args.ckpt, map_location="cpu")
    model = build(ckpt["config"], ckpt).to(args.device)
    campaign = None if args.split == "all" else args.split
    ds = PristineDataset(manifest=args.manifest, campaign=campaign)
    loader = DataLoader(ds, batch_size=4, shuffle=False, num_workers=0)

    if args.tta:
        jitters = [(0, 0), (args.tta, 0), (-args.tta, 0), (0, args.tta), (0, -args.tta)]
    else:
        jitters = [(0, 0)]
    n = correct = occupied_ok = occ_n = 0
    abs_err = 0.0
    corrections = 0
    exact = 0
    bar_ok_n = bar_total = 0
    rows = []
    for i, (x, points, bar, valid, bar_ok) in enumerate(loader):
        if args.tta:
            pl = None
            bl = None
            for j in range(x.shape[0]):
                row, path = ds.items[i * loader.batch_size + j]
                corners = [list(map(float, c)) for c in row["corners"]]
                acc_p = acc_b = None
                for dx, dy in jitters:
                    cj = [[c[0] + dx, c[1] + dy] for c in corners]
                    img = warp_field(path, cj)
                    xj = torch.from_numpy(
                        __import__("numpy").asarray(img, dtype="float32") / 255.0
                    ).permute(2, 0, 1).unsqueeze(0).to(args.device)
                    pj, bj = model(xj)
                    pj = torch.softmax(pj, -1)
                    bj = torch.softmax(bj, -1)
                    acc_p = pj if acc_p is None else acc_p + pj
                    acc_b = bj if acc_b is None else acc_b + bj
                acc_p = acc_p / len(jitters)
                acc_b = acc_b / len(jitters)
                pl = acc_p if pl is None else torch.cat([pl, acc_p], 0)
                bl = acc_b if bl is None else torch.cat([bl, acc_b], 0)
        else:
            pl, bl = model(x.to(args.device))
        pred = pl.argmax(-1).cpu()
        bpred = bl.argmax(-1).cpu()
        for j in range(x.shape[0]):
            row, path = ds.items[i * loader.batch_size + j]
            p = pred[j] - G.COUNT_OFFSET
            t = points[j] - G.COUNT_OFFSET
            wrong = int((p != t).sum().item())
            corr = int((p != t).sum().item()) + int((bpred[j] != bar[j]).sum().item())
            exact_board = int(wrong == 0 and (bpred[j] == bar[j]).all().item())
            correct += int((p == t).sum().item())
            occupied_ok += int(((p > 0) == (t > 0)).sum().item())
            abs_err += float((p - t).abs().sum().item())
            corrections += corr
            exact += exact_board
            n += 24
            occ_n += 24
            if not row.get("occluded_bar"):
                bar_total += 2
                bar_ok_n += int((bpred[j] == bar[j]).sum().item())
            rows.append({"source_id": row["source_id"], "t": row["timestamp_s"],
                         "pred": p.tolist(), "truth": t.tolist(),
                         "bar_pred": bpred[j].tolist(), "bar_truth": bar[j].tolist(),
                         "wrong": wrong, "exact": exact_board})
        print(f"  {i + 1}/{len(loader)}", end="\r", flush=True)
    m = len(ds)
    summary = {
        "frames": m,
        "exact": exact,
        "exact_rate": exact / max(m, 1),
        "point_acc": correct / max(n, 1),
        "occupancy_acc": occupied_ok / max(occ_n, 1),
        "mean_point_abs_err": abs_err / max(n, 1),
        "mean_corrections": corrections / max(m, 1),
        "bar_acc": bar_ok_n / max(bar_total, 1),
    }
    print("\n" + json.dumps(summary, indent=2))
    if args.out:
        json.dump({"summary": summary, "rows": rows}, open(args.out, "w"), indent=1)


if __name__ == "__main__":
    main()
