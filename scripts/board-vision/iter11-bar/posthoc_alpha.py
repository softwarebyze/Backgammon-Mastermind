#!/usr/bin/env python3
"""POST-HOC diagnostic, not pre-registered.

Alpha interpolation between v10 bar head and T2e4a50, chosen
after seeing pre-registered results. Numbers here cannot support
adoption on their own; any candidate from this sweep needs a
fresh-seed synthetic confirmation plus coordinator honest cells.
Expanded94 partly development-set. No em dashes.
"""
import json
import os

import numpy as np

import bar_common as B
from finalize import load_bar


def main():
    _, _, base_bar = B.load_v10()
    trained = load_bar(os.path.join(B.HERE, "model_bar_T2e4a50.npz"))
    synth = B.synthetic_selection(workers=2)
    expanded = B.expanded94()
    baseline = B.evaluate_candidate(base_bar, synth, expanded)
    out = {"note": "POST-HOC alpha sweep, not pre-registered; "
                   "expanded94 partly development-set",
           "baseline": baseline, "candidates": {}}
    for alpha in (0.35, 0.5, 0.65, 0.8):
        params = {k: ((1 - alpha) * base_bar[k] + alpha * trained[k]
                      ).astype(np.float32) for k in B.I.PARAM_KEYS}
        for shift in ("none", "C_cross", "C_dy"):
            name = f"T2e4a50_interp{alpha}_{shift}"
            result = B.evaluate_candidate(params, synth, expanded,
                                          shift_name=shift)
            ok, reasons = B.guardrails(result, baseline)
            result["guardrails_ok"] = ok
            result["guardrail_reasons"] = reasons
            out["candidates"][name] = result
            print(name, "OK" if ok else "no", B.brief(result),
                  ("; ".join(reasons) if reasons else ""), flush=True)
    with open(os.path.join(B.HERE, "metrics-posthoc-alpha.json"),
              "w") as f:
        json.dump(out, f, indent=1)
    print("wrote metrics-posthoc-alpha.json")


if __name__ == "__main__":
    main()
