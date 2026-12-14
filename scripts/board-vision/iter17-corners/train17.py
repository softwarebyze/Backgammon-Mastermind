#!/usr/bin/env python3
"""Train iter17 rectified verifier. One run, pre-registered:
10 epochs, batch 64, AdamW lr 0.002 OneCycle, BCE pos weight from
label counts, torch threads 2. Checkpoint by dev gate objective.
No em dashes.
"""
import json
import os
import sys

import numpy as np
import torch
import torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from verifier17 import Verifier  # noqa: E402
from gate17 import select_gate  # noqa: E402

torch.set_num_threads(2)
torch.manual_seed(17)
rng = np.random.default_rng(17)


def load(split):
    imgs = np.load(os.path.join(HERE, f"rect-{split}-images.npy"),
                   mmap_mode="r")
    feats = np.load(os.path.join(HERE, f"rect-{split}-feats.npy"))
    metas = [json.loads(l) for l in
             open(os.path.join(HERE, f"rect-{split}-meta.jsonl"))]
    return imgs, feats, metas


def predict(model, imgs, feats):
    model.eval()
    out = []
    with torch.no_grad():
        for i in range(0, len(feats), 128):
            batch = np.asarray(imgs[i:i + 128]).astype(np.float32) / 255.0
            x = torch.from_numpy(batch).permute(0, 3, 1, 2)
            logit = model(x, torch.from_numpy(feats[i:i + 128]))
            out.extend(torch.sigmoid(logit).numpy().tolist())
    model.train()
    return out


def main():
    tr_imgs, tr_feats, tr_metas = load("train")
    dv_imgs, dv_feats, dv_metas = load("dev")
    labels = np.array([m["label"] for m in tr_metas], np.float32)
    pos_w = float((labels == 0).sum() / max((labels == 1).sum(), 1))
    print("train examples", len(labels), "pos", int((labels == 1).sum()),
          "neg", int((labels == 0).sum()), "pos_weight", round(pos_w, 3),
          flush=True)
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--run2", action="store_true")
    args = ap.parse_args()
    # Run 2 (dev-evidence only, held-out untouched): hard-harm
    # oversampling weights, perturbed negatives downweighted,
    # 14 epochs lr 0.0015. Run 1 dev gate accept was 22/600 at
    # dev harm zero, occluded harm median verifier 0.302.
    hard = {"occluded", "rectlike", "broadcast_panel", "cropped",
            "partial", "double", "stretched"}
    weights = np.ones(len(labels), np.float32)
    if args.run2:
        for i, m in enumerate(tr_metas):
            if m["crop_kind"] == "perturbed":
                weights[i] = 0.4
            elif m["variant"] in hard:
                weights[i] = 4.0
            elif m["presence"] == 0:
                weights[i] = 1.5
    model = Verifier()
    print("params", sum(p.numel() for p in model.parameters()),
          flush=True)
    lr = 0.0015 if args.run2 else 0.002
    opt = torch.optim.AdamW(model.parameters(), lr=lr,
                            weight_decay=1e-4)
    epochs, batch = (14 if args.run2 else 10), 64
    steps = epochs * ((len(labels) + batch - 1) // batch)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, lr, steps)
    best = None
    log = []
    for epoch in range(epochs):
        order = rng.permutation(len(labels))
        tot, nb = 0.0, 0
        for i in range(0, len(order), batch):
            idx = order[i:i + batch]
            arr = np.asarray(tr_imgs[idx]).astype(np.float32) / 255.0
            # Augmentation: flips, color jitter, occasional gray.
            if rng.random() < 0.5:
                arr = arr[:, :, ::-1, :].copy()
            if rng.random() < 0.5:
                arr = arr[:, ::-1, :, :].copy()
            arr = arr * rng.uniform(0.8, 1.2) + rng.uniform(-0.06, 0.06)
            if rng.random() < 0.12:
                g = arr.mean(axis=3, keepdims=True)
                arr = np.repeat(g, 3, axis=3)
            arr = np.clip(arr, 0, 1).astype(np.float32)
            x = torch.from_numpy(arr).permute(0, 3, 1, 2)
            logit = model(x, torch.from_numpy(tr_feats[idx]))
            loss_vec = F.binary_cross_entropy_with_logits(
                logit, torch.from_numpy(labels[idx]),
                pos_weight=torch.tensor(pos_w), reduction="none")
            w = torch.from_numpy(weights[idx])
            loss = (loss_vec * w).sum() / w.sum()
            opt.zero_grad()
            loss.backward()
            opt.step()
            sched.step()
            tot += float(loss)
            nb += 1
        probs = predict(model, dv_imgs, dv_feats)
        dev_recs = [dict(m, verifier=float(p))
                    for m, p in zip(dv_metas, probs)]
        t, info = select_gate(dev_recs)
        key = (info["dev_harm_accepts"] + info["dev_accepted_cat"],
               -info["dev_target_accept_rate"],
               info["dev_accepted_mean_eq"])
        rec = dict(epoch=epoch, loss=round(tot / nb, 4), gate_t=t,
                   **info)
        log.append(rec)
        print(json.dumps(rec), flush=True)
        if best is None or key < best[0]:
            best = (key, epoch)
            torch.save(dict(state_dict=model.state_dict(), epoch=epoch,
                            dev=info, gate_t=t),
                       os.path.join(HERE, "verifier-iter17-best.pt"))
    torch.save(dict(state_dict=model.state_dict(), epoch=epochs - 1),
               os.path.join(HERE, "verifier-iter17-final.pt"))
    with open(os.path.join(HERE, "train-log-iter17.json"), "w") as f:
        json.dump(dict(pos_weight=pos_w, best_epoch=best[1],
                       epochs=log), f, indent=1)
    print("best epoch", best[1], flush=True)


if __name__ == "__main__":
    main()
