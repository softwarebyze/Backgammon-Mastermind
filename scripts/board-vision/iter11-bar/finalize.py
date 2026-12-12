#!/usr/bin/env python3
"""Cross pre-registered best decode config onto trained heads.

Also crop-context cross onto the best trained head, and synthetic
raw signed slices by height and sign for baseline versus the
best candidate. Selection data only, expanded94 partly
development-set. No em dashes.
"""
import hashlib
import json
import os

import numpy as np

import bar_common as B


def load_bar(path):
    with np.load(path) as z:
        return {k: z["bar_" + k].astype(np.float32)
                for k in B.I.PARAM_KEYS}


def raw_slices(bar_params, synth, shift_name="none"):
    point_probs24, bar_feats, labels, variant = synth
    q = B.I.apply_temperature(B.bar_q(bar_params, bar_feats, shift_name))
    pred = q.argmax(axis=1) - 8
    both = (labels[:, 24] > 0) & (labels[:, 25] < 0)
    signed = labels[:, 24] + labels[:, 25]
    out = {}
    variant = np.array(variant)
    for vname, vmask in (("id", variant == "id"),
                         ("auto_jitter", variant == "auto_jitter")):
        keep = vmask & ~both
        slices = {}
        for h in (0, 1, 2, 3):
            m = keep & (np.abs(signed) == h)
            slices[str(h)] = {
                "n": int(m.sum()),
                "accuracy": float((pred[m] == signed[m]).mean())
                if m.sum() else None}
        m = keep & (np.abs(signed) >= 4)
        slices["4+"] = {"n": int(m.sum()),
                        "accuracy": float((pred[m] == signed[m]).mean())
                        if m.sum() else None}
        for sname, m in (("positive", keep & (signed > 0)),
                         ("negative", keep & (signed < 0))):
            slices[sname] = {
                "n": int(m.sum()),
                "accuracy": float((pred[m] == signed[m]).mean()),
                "to_empty": int((pred[m] == 0).sum())}
        out[vname] = slices
    return out


def main():
    decode = json.load(open(os.path.join(
        B.HERE, "metrics-decode-grid.json")))
    train = json.load(open(os.path.join(
        B.HERE, "metrics-train-bar.json")))
    baseline = train["baseline"]
    # Best decode variant by pre-registered selection score.
    cands = {k: v for k, v in decode["results"].items()
             if k != "baseline"}
    best_decode_name = max(cands, key=lambda k: cands[k]["selection_score"])
    best_decode = cands[best_decode_name]
    print("best decode by score", best_decode_name,
          best_decode["selection_score"], flush=True)
    synth = B.synthetic_selection(workers=2)
    expanded = B.expanded94()
    _, _, base_bar = B.load_v10()
    out = {"note": "pre-registered cross; expanded94 partly "
                   "development-set",
           "best_decode_name": best_decode_name,
           "best_decode_config": best_decode.get("config", {}),
           "best_decode_b1": best_decode.get("b1", 0.0),
           "best_decode_shift": best_decode.get("shift", "none"),
           "baseline_raw_slices_synthetic": raw_slices(base_bar, synth),
           "crosses": {}, "crop_crosses": {}}
    trained = train["candidates"]
    for name, info in trained.items():
        params = load_bar(os.path.join(B.HERE, info["file"]))
        result = B.evaluate_candidate(
            params, synth, expanded,
            config=best_decode.get("config", {}),
            b1=best_decode.get("b1", 0.0),
            shift_name=best_decode.get("shift", "none"))
        ok, reasons = B.guardrails(result, baseline)
        result["guardrails_ok"] = ok
        result["guardrail_reasons"] = reasons
        out["crosses"][name] = result
        print("cross", name, "OK" if ok else "no", B.brief(result),
              ("; ".join(reasons) if reasons else ""), flush=True)
    # Best trained head at baseline DP: guardrail-ok first, then score.
    def rank_key(item):
        name, info = item
        r = info["result"]
        return (bool(r.get("guardrails_ok")), r["selection_score"])
    best_trained_name, best_trained = max(trained.items(), key=rank_key)
    print("best trained", best_trained_name, flush=True)
    out["best_trained_name"] = best_trained_name
    params = load_bar(os.path.join(B.HERE, best_trained["file"]))
    out["best_trained_raw_slices_synthetic"] = raw_slices(params, synth)
    for shift in ("C_dx", "C_dy", "C_cross"):
        result = B.evaluate_candidate(params, synth, expanded,
                                      shift_name=shift)
        ok, reasons = B.guardrails(result, baseline)
        result["guardrails_ok"] = ok
        result["guardrail_reasons"] = reasons
        out["crop_crosses"][shift] = result
        print("crop cross", shift, "OK" if ok else "no",
              B.brief(result),
              ("; ".join(reasons) if reasons else ""), flush=True)
    with open(os.path.join(B.HERE, "metrics-final-cross.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("wrote metrics-final-cross.json")


if __name__ == "__main__":
    main()
