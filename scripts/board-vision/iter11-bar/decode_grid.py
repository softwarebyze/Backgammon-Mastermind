#!/usr/bin/env python3
"""Pre-registered decode-only grid plus crop context variants.

Frozen v10 head. Selection synthetic fresh seed0 1110900 plus
expanded94 macro/LOSO (partly development-set). See
PREREGISTRATION.md. No em dashes.
"""
import json
import os
import time

import bar_common as B

VARIANTS = []
for gamma in (0, 0.5, 1.0, 1.5, 2.0, 3.0):
    VARIANTS.append((f"gamma{gamma}", {"bar_pair_gamma": gamma}, 0.0, "none"))
for flat in (-0.6, -0.4, -0.25, -0.15, 0.15):
    VARIANTS.append((f"flat{flat}", {"bar_flat": flat}, 0.0, "none"))
for temp in (0.7, 0.85, 1.15, 1.3):
    VARIANTS.append((f"temp{temp}", {"bar_temp": temp}, 0.0, "none"))
for per in (-0.2, -0.1, 0.1):
    VARIANTS.append((f"per{per}", {"bar_per": per}, 0.0, "none"))
for b1 in (0.15, 0.3):
    VARIANTS.append((f"b1_{b1}", {}, b1, "none"))
VARIANTS.append(("combo_flat-0.25_temp0.85",
                 {"bar_flat": -0.25, "bar_temp": 0.85}, 0.0, "none"))
VARIANTS.append(("combo_flat-0.25_gamma1",
                 {"bar_flat": -0.25, "bar_pair_gamma": 1.0}, 0.0, "none"))
VARIANTS.append(("combo_flat-0.15_temp0.85_gamma1.5",
                 {"bar_flat": -0.15, "bar_temp": 0.85,
                  "bar_pair_gamma": 1.5}, 0.0, "none"))
for shift in ("C_dx", "C_dy", "C_cross"):
    VARIANTS.append((shift, {}, 0.0, shift))


def main():
    t0 = time.time()
    _, _, bar = B.load_v10()
    synth = B.synthetic_selection(workers=2)
    expanded = B.expanded94()
    baseline = B.evaluate_candidate(bar, synth, expanded)
    print("baseline", B.brief(baseline), flush=True)
    results = {"baseline": baseline}
    summary = {}
    for name, config, b1, shift in VARIANTS:
        result = B.evaluate_candidate(bar, synth, expanded,
                                      config=config, b1=b1,
                                      shift_name=shift)
        ok, reasons = B.guardrails(result, baseline)
        result["guardrails_ok"] = ok
        result["guardrail_reasons"] = reasons
        result["config"] = config
        result["b1"] = b1
        result["shift"] = shift
        results[name] = result
        summary[name] = {"ok": ok, "reasons": reasons,
                         "score": result["selection_score"]}
        print(name, "OK" if ok else "no", B.brief(result),
              ("; ".join(reasons) if reasons else ""), flush=True)
    ranked = sorted(summary.items(), key=lambda kv: -kv[1]["score"])
    print("ranked by selection score:", flush=True)
    for name, s in ranked:
        print(f"  {name} score {s['score']:.4f} ok {s['ok']}",
              flush=True)
    out = {"note": "pre-registered grid, frozen v10 head; synthetic "
                   "fresh seed0 1110900; expanded94 partly "
                   "development-set",
           "summary": summary, "results": results,
           "seconds": time.time() - t0}
    with open(os.path.join(B.HERE, "metrics-decode-grid.json"), "w") as f:
        json.dump(out, f, indent=1)
    print(f"wrote metrics-decode-grid.json in {out['seconds']:.0f}s")


if __name__ == "__main__":
    main()
