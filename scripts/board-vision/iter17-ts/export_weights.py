#!/usr/bin/env python3
"""Export candidate v14 weights from npz to weights-v14.json.

Candidate: v14 G36e1a10 point head plus bar head F2e2a275 frozen
(iter14-train/model_v14_candidateG36e1a10.npz, sha256 in
candidate-config-v14.json). Reproducible: no randomness, fixed key
order, float32 values printed with 9 significant digits, which
round-trips float32 exactly through a float64 JSON parse followed by
Float32Array conversion. The script asserts the source sha256 and
every array shape before writing. No em dashes.

Usage: python3 export_weights.py [npz_path] [out_path]
Defaults resolve relative to this file, so it runs from anywhere.
"""
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_NPZ = os.path.join(
    HERE, "..", "iter14-train", "model_v14_candidateG36e1a10.npz")
DEFAULT_OUT = os.path.join(HERE, "weights-v14.json")
EXPECTED_SHA256 = (
    "844adc8fbd7deb070057cfb89ba2bd1274d3023075b5b019d65628d2c23884a3")
PARAM_KEYS = ("cw1", "cb1", "cw2", "cb2", "cw3", "cb3", "w4", "b4",
              "w5", "b5")
EXPECTED_SHAPES = {
    "cw1": (27, 20), "cb1": (20,), "cw2": (240, 28), "cb2": (28,),
    "cw3": (84, 28), "cb3": (28,), "w4": (784, 112), "b4": (112,),
    "w5": (112, 17), "b5": (17,),
}


def fmt_array(arr):
    """Nested JSON array text for a float32 array, 9 sig digits."""
    if arr.ndim == 1:
        return "[" + ",".join("%.9g" % float(v) for v in arr) + "]"
    return "[" + ",".join(fmt_array(row) for row in arr) + "]"


def main():
    npz_path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_NPZ
    out_path = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_OUT
    raw = open(npz_path, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    assert sha == EXPECTED_SHA256, (sha, EXPECTED_SHA256)
    meta = {
        "candidate": "v14 G36e1a10 point head plus bar head F2e2a275 frozen",
        "source_npz": "iter14-train/model_v14_candidateG36e1a10.npz",
        "source_sha256": sha,
        "temperature": 1.12,
        "decline_min_conf": 0.6,
        "bar_margin_tau": 0.55,
        "bar_pair_gamma": 2.0,
        "flag_cuts": {
            "manual": {"priority": 0.53, "needsCheck": 0.79,
                       "barEscalation": 0.38},
            "auto": {"priority": 0.50, "needsCheck": 0.81,
                     "barEscalation": 0.35},
        },
        "shapes": {k: list(v) for k, v in EXPECTED_SHAPES.items()},
        "note": ("Candidate-only constants. Flag cuts are development-set "
                 "derived (iter16 LOSO expanded94). Mandatory review "
                 "retained; decline is a routing state into review."),
    }
    with np.load(npz_path) as z:
        assert set(z.files) == {
            f"{head}_{k}" for head in ("point", "bar") for k in PARAM_KEYS
        }, z.files
        heads = {}
        for head in ("point", "bar"):
            heads[head] = {}
            for k in PARAM_KEYS:
                arr = z[f"{head}_{k}"]
                assert arr.dtype == np.float32, (head, k, arr.dtype)
                assert arr.shape == EXPECTED_SHAPES[k], (head, k, arr.shape)
                heads[head][k] = arr
    parts = ['{"meta":', json.dumps(meta, sort_keys=True)]
    for head in ("point", "bar"):
        parts.append(f',"{head}":{{')
        parts.append(",".join(
            f'"{k}":{fmt_array(heads[head][k])}' for k in PARAM_KEYS))
        parts.append("}")
    parts.append("}\n")
    text = "".join(parts)
    # Round-trip check: parse back, convert to float32, byte-compare.
    parsed = json.loads(text)
    for head in ("point", "bar"):
        for k in PARAM_KEYS:
            back = np.asarray(parsed[head][k], dtype=np.float64).astype(
                np.float32)
            assert back.shape == EXPECTED_SHAPES[k]
            assert back.tobytes() == heads[head][k].tobytes(), (head, k)
    with open(out_path, "w") as f:
        f.write(text)
    n_params = sum(int(np.prod(s)) for s in EXPECTED_SHAPES.values()) * 2
    print(f"wrote {out_path}: {len(text)} bytes, {n_params} params, "
          f"source sha256 {sha}, float32 round-trip exact")


if __name__ == "__main__":
    main()
