#!/usr/bin/env python3
"""Python reference outputs for TS parity, iteration 17.

Renders synthetic rectified boards with the v14 renderer
(prototype_v14.render_board, TRAIN_THEMES plus TEST_THEMES,
REAL_BOARD_THEMES, HARD_PAIR_THEMES), adds degenerate edge boards
(uniform, black, white, noise, gradient), and runs the exact
candidate pipeline: inference_v14 features and forward, temperature
1.12, harness sign flip, bar_dp CANDIDATE_CONFIG, bar margin tau
0.55, decline min-conf 0.6, iter16 flag cuts with bar escalation and
the standing always-flag bar rule. Corner mode and sign alternate
so all four combinations are exercised.

Writes parity-inputs.bin.gz (uint8 RGB boards concatenated),
parity-feats.bin.gz (uint8 features concatenated), and
parity-reference.json (manifest plus per-board logits, tempered
label-space probabilities, counts, chosen probs, flags, decline).
Logits come from a numpy replication of the forward pass stopped
before softmax, asserted against inference_v14.forward softmax.
No em dashes.
"""
import gzip
import importlib.util
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path))
    spec.loader.exec_module(mod)
    return mod


inf = load("inference_v14", os.path.join(
    ROOT, "iter14-train", "sim-prototype-v14", "inference_v14.py"))
proto = load("prototype_v14", os.path.join(
    ROOT, "iter14-train", "sim-prototype-v14", "prototype_v14.py"))
bar = load("bar_dp", os.path.join(ROOT, "iter14-train", "bar_dp.py"))
harness = load("eval_real", os.path.join(ROOT, "iter3-eval", "eval_real.py"))

PARAMS = inf.load_params(os.path.join(
    ROOT, "iter14-train", "model_v14_candidateG36e1a10.npz"))

FLAG_CUTS = {
    "manual": dict(priority=0.53, needs=0.79, bar_esc=0.38),
    "auto": dict(priority=0.50, needs=0.81, bar_esc=0.35),
}


def forward_logits(params, feats_uint8):
    """inference_v14.forward stopped before softmax (float32)."""
    x = feats_uint8.reshape(-1, inf.FEAT_H, inf.FEAT_W, 3).astype(
        np.float32) / 127.5 - 1.0
    b = x.shape[0]
    col1 = inf._im2col2d(x)
    h1 = np.maximum((col1 @ params["cw1"] + params["cb1"]).reshape(
        b, inf.FEAT_H, inf.CONV_W, -1), 0)
    zones = [h1[:, :, z * inf.ZONE_W:(z + 1) * inf.ZONE_W, :]
             for z in range(3)]
    pooled = np.concatenate(
        [zones[0].max(axis=2), zones[1].max(axis=2),
         zones[1].mean(axis=2), zones[2].max(axis=2)], axis=2)
    col2 = inf._im2col1d(pooled)
    h2 = np.maximum((col2 @ params["cw2"] + params["cb2"]).reshape(
        b, inf.FEAT_H, -1), 0)
    col3 = inf._im2col1d(h2)
    h3 = np.maximum((col3 @ params["cw3"] + params["cb3"]).reshape(
        b, inf.FEAT_H, -1), 0)
    h4 = np.maximum(h3.reshape(b, -1) @ params["w4"] + params["b4"], 0)
    return h4 @ params["w5"] + params["b5"]


def assign_flags(chosen, qnet, mode):
    cuts = FLAG_CUTS[mode]
    escalated = bool(qnet < cuts["bar_esc"])
    tiers = []
    for s in range(26):
        if chosen[s] < cuts["priority"]:
            tiers.append("priority-check")
        elif chosen[s] < cuts["needs"]:
            tiers.append("needs-check")
        else:
            tiers.append(None)
    for s in (24, 25):
        if escalated:
            tiers[s] = "priority-check"
        elif tiers[s] is None:
            tiers[s] = "needs-check"
    flagged = [(s, tiers[s], float(chosen[s])) for s in range(26)
               if tiers[s] is not None]
    flagged.sort(key=lambda f: (0 if f[1] == "priority-check" else 1,
                                f[2], f[0]))
    flags = [dict(strip=s, tier=t, queueRank=i)
             for i, (s, t, _) in enumerate(flagged)]
    return flags, tiers, escalated


def reference_board(arr, corner_mode, positive_is_lighter):
    feats = inf.extract_features(arr)
    point_logits = forward_logits(PARAMS["point"], feats)
    bar_logits = forward_logits(PARAMS["bar"], feats[24:26])
    # Assert the logits replication against the shipped forward.
    for params, lg, f in ((PARAMS["point"], point_logits, feats),
                          (PARAMS["bar"], bar_logits, feats[24:26])):
        shifted = lg - lg.max(axis=1, keepdims=True)
        e = np.exp(shifted)
        probs = e / e.sum(axis=1, keepdims=True)
        ref = inf.forward(params, f)
        assert np.abs(probs - ref).max() < 1e-6, np.abs(probs - ref).max()
    probs_model = inf.predict_probs(arr, PARAMS)  # tempered, model space
    sign = 1 if positive_is_lighter else -1
    probs_label = harness.probs_to_label_space(
        np.asarray(probs_model, dtype=np.float64), sign)
    counts, chosen = bar.decode_totals_dp_bar(
        probs_label, bar.CANDIDATE_CONFIG)
    q = probs_label[24]
    top2 = np.partition(q, -2)[-2:]
    margin = float(top2.max() - top2.min())
    qnet = float(q[int(counts[24]) + int(counts[25]) + 8])
    min_conf = float(chosen[:26].min())
    reasons = []
    if min_conf < 0.6:
        reasons.append("min-conf")
    if margin < 0.55:
        reasons.append("bar-margin")
    flags, tiers, escalated = assign_flags(chosen, qnet, corner_mode)
    return feats, dict(
        cornerMode=corner_mode,
        positiveIsLighter=bool(positive_is_lighter),
        pointLogits=point_logits.astype(np.float64).tolist(),
        barLogits=bar_logits.astype(np.float64).tolist(),
        probsLabel=probs_label.tolist(),
        counts=[int(v) for v in counts],
        chosenProb=[float(v) for v in chosen],
        flags=flags,
        tiers=tiers,
        barEscalated=escalated,
        barMargin=margin,
        barDecodedNetProb=qnet,
        minChosenProb=min_conf,
        declined=bool(reasons),
        declineReasons=reasons,
    )


def main():
    themes = (proto.TRAIN_THEMES + proto.TEST_THEMES
              + proto.REAL_BOARD_THEMES + proto.HARD_PAIR_THEMES)
    slices = ["clean", "glare", "tilt", "dim", "overlap", "hand"]
    styles = ["test", "mild", "shadow", "materials"]
    boards = []
    manifest = []
    n_synth = 48
    for i in range(n_synth):
        rng = np.random.default_rng(
            np.random.SeedSequence([1717, i, 101]))
        style_rng = np.random.default_rng(
            np.random.SeedSequence([1717, i, 202]))
        slice_name = slices[i % len(slices)]
        style_mode = styles[i % len(styles)]
        style = proto.sample_style(style_rng, style_mode)
        arr, lab = proto.render_board(rng, themes, slice_name, style=style)
        arr = np.asarray(arr, dtype=np.uint8)
        assert arr.shape == (270, 360, 3), arr.shape
        boards.append(arr)
        manifest.append(dict(kind="synthetic", index=i, slice=slice_name,
                             style=style_mode,
                             truth=[int(v) for v in lab]))
    edge = []
    edge.append(("uniform128", np.full((270, 360, 3), 128, np.uint8)))
    edge.append(("black", np.zeros((270, 360, 3), np.uint8)))
    edge.append(("white", np.full((270, 360, 3), 255, np.uint8)))
    noise_rng = np.random.default_rng(4242)
    edge.append(("noise", noise_rng.integers(
        0, 256, size=(270, 360, 3), dtype=np.uint8)))
    grad = np.zeros((270, 360, 3), np.uint8)
    grad[:, :, 0] = np.linspace(0, 255, 360, dtype=np.uint8)[None, :]
    grad[:, :, 1] = np.linspace(255, 0, 270, dtype=np.uint8)[:, None]
    grad[:, :, 2] = 96
    edge.append(("gradient", grad))
    for name, arr in edge:
        boards.append(arr)
        manifest.append(dict(kind="edge", name=name))

    refs = []
    feats_all = []
    exact = 0
    for i, arr in enumerate(boards):
        corner_mode = "manual" if (i // 2) % 2 == 0 else "auto"
        positive_is_lighter = (i % 2 == 0)
        feats, ref = reference_board(arr, corner_mode, positive_is_lighter)
        feats_all.append(feats)
        refs.append(ref)
        if manifest[i]["kind"] == "synthetic" and positive_is_lighter:
            if ref["counts"][:26] == manifest[i]["truth"][:26]:
                exact += 1
    inputs = np.stack(boards).astype(np.uint8)
    feats_arr = np.stack(feats_all).astype(np.uint8)
    with gzip.open(os.path.join(HERE, "parity-inputs.bin.gz"), "wb",
                   compresslevel=6) as f:
        f.write(inputs.tobytes())
    with gzip.open(os.path.join(HERE, "parity-feats.bin.gz"), "wb",
                   compresslevel=6) as f:
        f.write(feats_arr.tobytes())
    out = dict(
        note=("Python reference for TS parity. Synthetic boards from "
              "prototype_v14 renderer, seeds SeedSequence([1717, i, "
              "101/202]). Not an accuracy evaluation."),
        boardShape=[270, 360, 3],
        nBoards=len(boards),
        manifest=manifest,
        boards=refs,
    )
    with open(os.path.join(HERE, "parity-reference.json"), "w") as f:
        json.dump(out, f)
    declined = sum(r["declined"] for r in refs)
    print(f"boards {len(boards)} ({n_synth} synthetic, {len(edge)} edge), "
          f"declined {declined}/{len(boards)}, "
          f"synthetic exact (sign +1 subset, sanity only) {exact}")
    for name in ("parity-inputs.bin.gz", "parity-feats.bin.gz",
                 "parity-reference.json"):
        print(name, os.path.getsize(os.path.join(HERE, name)))


if __name__ == "__main__":
    main()
