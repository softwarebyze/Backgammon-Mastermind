#!/usr/bin/env python3
"""Iteration 9 combined eval: v9 on all157 after merging iter9 pristine14
and iter9 corner refits for additions18. Pristine14 was first evaluated
with frozen v8 by iter9-data; v9 selection never used pristine14,
unseen31, or additions18. Expanded94 partly development-set.
Totals DP, decline 0.6, sign by positive_is_lighter. No em dashes."""
import importlib.util, json, os, sys
ROOT = os.path.expanduser("~/workspace/board-vision-sim-loop")
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path)); spec.loader.exec_module(mod)
    return mod
ev = load("eval_v9", os.path.join(ROOT, "iter9-train", "eval_v9.py"))
harness = ev.harness
LABELS = os.path.expanduser("~/workspace/goals/backgammon-mastermind-board-scanner/hidden_files/real-eval-labels.jsonl")
rows = harness.load_labels(LABELS)
PRISTINE9 = {"XiqTdC_CG4M","oM9nZr1YBNg","VX8xf8BKN-w","qmzJObOuKb4"}
subsets = {
 "expanded94": [r for r in rows if r["source_id"] in ev.EXPANDED_SOURCES],
 "unseen31": [r for r in rows if r["source_id"] in ev.UNSEEN_SOURCES],
 "additions18": [r for r in rows if r["source_id"] not in ev.KNOWN_SOURCES and r["source_id"] not in PRISTINE9],
 "pristine14_iter9": [r for r in rows if r["source_id"] in PRISTINE9],
 "all157": rows,
}
print({k: len(v) for k, v in subsets.items()})
assert [len(subsets[k]) for k in ("expanded94","unseen31","additions18","pristine14_iter9","all157")] == [94,31,18,14,157]
auto = {}
for name in ("iter6-combined/auto-corners-108.json","iter7-data/auto-corners-pristine-iter7.json","iter9-data/auto-corners-pristine-iter9.json"):
    auto.update(json.load(open(os.path.join(ROOT, name))))
refit_raw = json.load(open(os.path.join(ROOT,"iter8-corners","corners-refit-iter8.json")))
refit = {k: v["board_corners_px_refit_iter8"] for k,v in refit_raw.items() if isinstance(v,dict) and "board_corners_px_refit_iter8" in v}
# manual: label corners now include iter9 refits for additions18; iter8 refit map overrides older rows as in eval_v9
manual = {ev.key(r): refit.get(ev.key(r), r["board_corners_px"]) for r in rows}
missing = [r for r in rows if ev.key(r) not in auto]
print("missing auto", [ev.key(r) for r in missing])
if missing:
    detector = load("corner_detect_v4", os.path.join(ROOT,"iter4-corners","corner_detect_v4.py"))
    for r in missing:
        corners, score, info = detector.detect_corners(r["frame_path"], return_info=True)
        auto[ev.key(r)] = [list(c) for c in corners]
models = {
 "v9": (os.path.join(ROOT,"iter9-train","sim-prototype-v9","inference_v9.py"), os.path.join(ROOT,"iter9-train","model_v9.npz")),
 "v8": (os.path.join(ROOT,"iter8-train","sim-prototype-v8","inference_v8.py"), os.path.join(ROOT,"iter8-train","model_v8.npz")),
}
results = {"note":"v9 adopted Be1a50; selection held-out synthetic plus expanded94 macro/LOSO only; pristine14 first eval v8 in iter9-data, v9 here; additions18 manual corners refit iter9 geometry-only, re-evaluation; expanded94 partly development-set; decline 0.6 totals DP","subsets":{}}
for sname, srows in subsets.items():
    results["subsets"][sname] = {"n": len(srows), "models": {}}
    for mname,(inf,mp) in models.items():
        if mname=="v8" and sname not in ("pristine14_iter9","additions18","all157"): continue
        model = harness.StripModel(inf, mp)
        for corner, cmap in (("manual",manual),("auto",auto)):
            recs = ev.collect(srows, model, cmap)
            m = ev.stats(recs); m.update(ev.macro_and_loso(recs))
            results["subsets"][sname]["models"][f"{mname}_{corner}"] = m
            print(sname,mname,corner,f"exact {m['exact']}",f"pp {100*m['per_point']:.1f}%",f"corr {m['mean_corrections']:.2f}",f"decline {100*m['decline_rate']:.0f}%",f"conf-wrong {m['confident_wrong']}",f"empty {100*m['empty_accuracy']:.1f}%",f"occ {100*m['occupied_accuracy']:.1f}%",f"bar-nz {m['bar_nonzero']}",f"bar-fp {m['bar_empty_to_occupied']}",flush=True)
            if sname=="all157" and mname=="v9":
                with open(os.path.join(ROOT,"iter9-combined",f"per-frame-v9-{corner}-157.jsonl"),"w") as f:
                    for r in recs:
                        f.write(json.dumps({"source_id":r["source_id"],"frame":r["frame"],"pred":[int(v) for v in r["pred"]],"truth":[int(v) for v in r["truth"]]})+"\n")
json.dump(results, open(os.path.join(ROOT,"iter9-combined","metrics-v9-all157.json"),"w"), indent=1)
print("wrote metrics-v9-all157.json")
