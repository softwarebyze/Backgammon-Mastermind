"""Export the four strip checkpoints to one JSON asset for the TypeScript reader."""
from pathlib import Path
import json
import torch

ROOT = Path(__file__).resolve().parents[3]
MODELS = ROOT / "data" / "board-vision" / "models"
OUT = ROOT / "assets" / "board-vision" / "real-strip-models.json"

COUNT_CONVS = [
    (2, 2, 3, 3, 1, 0),
    (2, 2, 3, 3, 1, 0),
    (2, 2, 3, 3, 1, 0),
    (1, 1, 5, 1, 2, 0),
]
WIDE_CONVS = [
    (2, 1, 3, 3, 1, 1),
    (2, 1, 3, 3, 1, 1),
    (2, 2, 3, 3, 1, 1),
    (2, 2, 3, 3, 1, 1),
    (2, 1, 5, 3, 2, 1),
]


def rounded(tensor):
    return [round(float(v), 6) for v in tensor.flatten().tolist()]


def export(name, cfg, state, convs, offset=False):
    layers = []
    for i, (sh, sw, kh, kw, ph, pw) in enumerate(convs):
        weight = state[f"features.{i * 2}.weight"]
        bias = state[f"features.{i * 2}.bias"]
        if i == 0:
            in_ch = weight.shape[1]
        layers.append({
            "in": int(weight.shape[1]),
            "out": int(weight.shape[0]),
            "kh": int(kh),
            "kw": int(kw),
            "sh": int(sh),
            "sw": int(sw),
            "ph": int(ph),
            "pw": int(pw),
            "weight": rounded(weight),
            "bias": rounded(bias),
        })
    dense = []
    for key_in, key_out in [("head.1", "head.3")]:
        weight = state[f"{key_in}.weight"]
        dense.append({
            "in": int(weight.shape[1]),
            "out": int(weight.shape[0]),
            "weight": rounded(weight),
            "bias": rounded(state[f"{key_in}.bias"]),
        })
        weight = state[f"{key_out}.weight"]
        dense.append({
            "in": int(weight.shape[1]),
            "out": int(weight.shape[0]),
            "weight": rounded(weight),
            "bias": rounded(state[f"{key_out}.bias"]),
        })
    return {
        "kind": "offset" if offset else "count",
        "channels": int(state["features.0.weight"].shape[1]),
        "inputHeight": 80,
        "inputWidth": 24 if offset else int(cfg.get("input_width", 16)),
        "layers": layers,
        "dense": dense,
    }


def main():
    models = {}
    for key, filename, convs, offset in [
        ("rgb", "real-strip-rgb.pt", COUNT_CONVS, False),
        ("gray", "real-strip-gray.pt", COUNT_CONVS, False),
        ("occupancy", "real-strip-occupancy.pt", WIDE_CONVS, False),
        ("offset", "real-strip-offset.pt", WIDE_CONVS, True),
    ]:
        bundle = torch.load(MODELS / filename, map_location="cpu", weights_only=True)
        models[key] = export(key, dict(bundle["config"]), bundle["model"], convs, offset)
    payload = {
        "version": 1,
        "description": "Real strip board-vision models: rgb/gray count, wide occupancy, rgbg offset.",
        "models": models,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, separators=(",", ":")))
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
