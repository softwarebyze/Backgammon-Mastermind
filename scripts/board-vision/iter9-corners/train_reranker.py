#!/usr/bin/env python3
"""Train candidate reranker MLP on simulation candidates, iter9.

Predicts log corner error from structural features plus within-scene
z-scored features. Selection picks the candidate with lowest
predicted error per scene. No real frame used for training.
No em dashes.
"""
import json
import os

import numpy as np

from candidate_features import FEATURE_NAMES
from sim_corners import MODES

HERE = os.path.dirname(os.path.abspath(__file__))


def augment(feats, scene):
    """Append within-scene z-scored features."""
    out = np.zeros((len(feats), feats.shape[1] * 2), dtype=np.float32)
    out[:, :feats.shape[1]] = feats
    for s in np.unique(scene):
        sel = scene == s
        f = feats[sel]
        out[sel, feats.shape[1]:] = (f - f.mean(axis=0)) / (f.std(axis=0) + 1e-6)
    return out


class MLP:
    def __init__(self, rng, din, hidden=(96, 48)):
        dims = [din, *hidden, 1]
        self.w = []
        self.b = []
        for i in range(len(dims) - 1):
            self.w.append((rng.standard_normal((dims[i], dims[i + 1]),
                                               dtype=np.float32)
                           * np.sqrt(2.0 / dims[i])).astype(np.float32))
            self.b.append(np.zeros(dims[i + 1], np.float32))
        self.mw = [np.zeros_like(w) for w in self.w]
        self.vw = [np.zeros_like(w) for w in self.w]
        self.mb = [np.zeros_like(b) for b in self.b]
        self.vb = [np.zeros_like(b) for b in self.b]
        self.step = 0

    def forward(self, x, cache=False):
        acts = [x]
        h = x
        for i in range(len(self.w) - 1):
            h = np.maximum(h @ self.w[i] + self.b[i], 0)
            acts.append(h)
        out = h @ self.w[-1] + self.b[-1]
        if cache:
            self.acts = acts
        return out[:, 0]

    def train_batch(self, x, y, weights, lr):
        pred = self.forward(x, cache=True)
        diff = pred - y
        loss = float(np.average(diff ** 2, weights=weights))
        g = (2 * diff * weights / weights.sum()).astype(np.float32)[:, None]
        grads_w = [None] * len(self.w)
        grads_b = [None] * len(self.b)
        for i in reversed(range(len(self.w))):
            grads_w[i] = self.acts[i].T @ g
            grads_b[i] = g.sum(axis=0)
            if i > 0:
                g = (g @ self.w[i].T) * (self.acts[i] > 0)
        self.step += 1
        for i in range(len(self.w)):
            for param, grad, m, v in ((self.w[i], grads_w[i], self.mw[i], self.vw[i]),
                                      (self.b[i], grads_b[i], self.mb[i], self.vb[i])):
                m[:] = 0.9 * m + 0.1 * grad
                v[:] = 0.999 * v + 0.001 * grad * grad
                mh = m / (1 - 0.9 ** self.step)
                vh = v / (1 - 0.999 ** self.step)
                param -= lr * mh / (np.sqrt(vh) + 1e-8)
        return loss

    def save(self, path, mean, std):
        data = {"mean": mean, "std": std}
        for i, (w, b) in enumerate(zip(self.w, self.b)):
            data[f"w{i}"] = w
            data[f"b{i}"] = b
        np.savez(path, **data)

    @classmethod
    def load(cls, path):
        data = np.load(path)
        rng = np.random.default_rng(0)
        din = len(data["mean"])
        model = cls(rng, din)
        for i in range(len(model.w)):
            model.w[i] = data[f"w{i}"]
            model.b[i] = data[f"b{i}"]
        return model, data["mean"], data["std"]


def select_eval(pred, errs, scene, modes, label):
    picks, oracle, old_picks = [], [], []
    by_mode = {}
    for s in np.unique(scene):
        sel = np.where(scene == s)[0]
        pick = sel[np.argmin(pred[sel])]
        picks.append(errs[pick])
        oracle.append(errs[sel].min())
        by_mode.setdefault(MODES[modes[s]], []).append(errs[pick])
    out = {"set": label, "scenes": int(len(picks)),
           "pick_mean_px": round(float(np.mean(picks)), 1),
           "pick_median_px": round(float(np.median(picks)), 1),
           "pick_p90_px": round(float(np.percentile(picks, 90)), 1),
           "oracle_mean_px": round(float(np.mean(oracle)), 1),
           "by_mode_pick_mean": {k: round(float(np.mean(v)), 1)
                                 for k, v in by_mode.items()}}
    print(json.dumps(out), flush=True)
    return out


def main():
    train = np.load(os.path.join(HERE,"cand_train.npz"))
    val = np.load(os.path.join(HERE,"cand_val.npz"))
    x_train = augment(train["feats"], train["scene"])
    x_val = augment(val["feats"], val["scene"])
    mean, std = x_train.mean(axis=0), x_train.std(axis=0) + 1e-6
    x_train = ((x_train - mean) / std).astype(np.float32)
    x_val = ((x_val - mean) / std).astype(np.float32)
    y_train = np.log(train["errs"] + 5).astype(np.float32)
    weights = (np.exp(-train["errs"] / 55.0) + 0.05).astype(np.float32)
    rng = np.random.default_rng(11)
    model = MLP(rng, x_train.shape[1])
    n = len(x_train)
    best = None
    for epoch in range(84):
        lr = 0.0022 * (0.12 + 0.88 * 0.5 * (1 + np.cos(np.pi * epoch / 84)))
        order = rng.permutation(n)
        losses = []
        for s in range(0, n, 1024):
            idx = order[s:s + 1024]
            losses.append(model.train_batch(x_train[idx], y_train[idx],
                                            weights[idx], float(lr)))
        if (epoch + 1) % 6 == 0 or epoch == 83:
            print(f"epoch {epoch + 1} loss {np.mean(losses):.4f}", flush=True)
            vm = select_eval(model.forward(x_val), val["errs"],
                             val["scene"], val["modes"], f"sim_val_ep{epoch + 1}")
            if best is None or vm["pick_mean_px"] < best:
                best = vm["pick_mean_px"]
                model.save(os.path.join(HERE, "model_reranker_iter9.npz"),
                           mean, std)
    # Baselines on val: old_score pick, oracle.
    old_idx = FEATURE_NAMES.index("old_score")
    select_eval(-val["feats"][:, old_idx], val["errs"], val["scene"],
                val["modes"], "sim_val_old_score_pick")
    model, mean, std = MLP.load(os.path.join(HERE, "model_reranker_iter9.npz"))
    final = select_eval(model.forward(x_val), val["errs"], val["scene"],
                        val["modes"], "sim_val_reranker_best")
    json.dump({"final": final, "features": FEATURE_NAMES},
              open(os.path.join(HERE, "metrics-reranker-sim.json"), "w"),
              indent=1)


if __name__ == "__main__":
    main()
