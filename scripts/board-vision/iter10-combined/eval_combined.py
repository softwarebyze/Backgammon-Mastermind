#!/usr/bin/env python3
"""Iteration 10 combined eval on all170 after merging iter10 data:
Africa Open qmzJObOuKb4 sign correction (2 frames) plus 13 new
pristine frames from 4 sources, first evaluated frozen v9 by
iter10-data. V10 selection used held-out synthetic plus expanded94
macro/LOSO only; bar DP candidate selected on synthetic plus
expanded94/LOSO only. Pristine/unseen/additions are report-only
here. Expanded94 partly development-set. Totals DP, decline 0.6.
No em dashes."""
import importlib.util, json, os, sys
ROOT = os.path.expanduser("~/workspace/board-vision-sim-loop")
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path)); spec.loader.exec_module(mod)
    return mod
ev = load("eval_v9", os.path.join(ROOT, "iter9-train", "eval_v9.py"))
harness = ev.harness
bar = load("bar_dp", os.path.join(ROOT, "iter10-bar", "bar_dp.py"))
LABELS = os.path.expanduser("~/workspace/goals/backgammon-mastermind-board-scanner/hidden_files/real-eval-labels.jsonl")
rows = harness.load_labels(LABELS)
PRISTINE9 = {"XiqTdC_CG4M","oM9nZr1YBNg","VX8xf8BKN-w","qmzJObOuKb4"}
PRISTINE10 = {"XQmuMnjjR90","ZkEgDExAYUs","qqtPfwSsb0c","iNxNg_PUlDU"}
subsets = {
 "expanded94": [r for r in rows if r["source_id"] in ev.EXPANDED_SOURCES],
 "unseen31": [r for r in rows if r["source_id"] in ev.UNSEEN_SOURCES],
 "additions18": [r for r in rows if r["source_id"] not in ev.KNOWN_SOURCES and r["source_id"] not in PRISTINE9 and r["source_id"] not in PRISTINE10],
 "pristine14_iter9_corrected": [r for r in rows if r["source_id"] in PRISTINE9],
 "pristine13_iter10": [r for r in rows if r["source_id"] in PRISTINE10],
 "all170": rows,
}
print({k: len(v) for k, v in subsets.items()})
assert [len(subsets[k]) for k in ("expanded94","unseen31","additions18","pristine14_iter9_corrected","pristine13_iter10","all170")] == [94,31,18,14,13,170]
auto = {}
for name in ("iter6-combined/auto-corners-108.json","iter7-data/auto-corners-pristine-iter7.json","iter9-data/auto-corners-pristine-iter9.json","iter10-data/auto-corners-pristine-iter10.json"):
    auto.update(json.load(open(os.path.join(ROOT, name))))
refit_raw = json.load(open(os.path.join(ROOT,"iter8-corners","corners-refit-iter8.json")))
refit = {k: v["board_corners_px_refit_iter8"] for k,v in refit_raw.items() if isinstance(v,dict) and "board_corners_px_refit_iter8" in v}
manual = {ev.key(r): refit.get(ev.key(r), r["board_corners_px"]) for r in rows}
missing = [r for r in rows if ev.key(r) not in auto]
print("missing auto", [ev.key(r) for r in missing])
if missing:
    detector = load("corner_detect_v4", os.path.join(ROOT,"iter4-corners","corner_detect_v4.py"))
    for r in missing:
        corners, score, info = detector.detect_corners(r["frame_path"], return_info=True)
        auto[ev.key(r)] = [list(c) for c in corners]

def collect(rows_, model, corners_map, decoder):
    recs = []
    for row in rows_:
        corners = corners_map[ev.key(row)]
        arr = harness.warp_frame(row["frame_path"], corners)
        sign = 1 if row.get("positive_is_lighter", True) else -1
        probs = harness.probs_to_label_space(model.predict_probs(arr), sign)
        dp, chosen = decoder(probs)
        raw, _ = harness.decode_raw(probs)
        recs.append(dict(source_id=row["source_id"], frame=os.path.basename(row["frame_path"]),
                         pos_color=row["positive_color"], neg_color=row["negative_color"],
                         truth=harness.label_strips(row), pred=dp, raw=raw, chosen=chosen, probs=probs))
    return recs

decoders = {
 "dp": lambda p: harness.decode_totals_dp(p),
 "bardp": lambda p: bar.decode_totals_dp_bar(p, bar.CANDIDATE_CONFIG),
}
models = {
 "v9": (os.path.join(ROOT,"iter9-train","sim-prototype-v9","inference_v9.py"), os.path.join(ROOT,"iter9-train","model_v9.npz")),
 "v10": (os.path.join(ROOT,"iter10-train","sim-prototype-v10","inference_v10.py"), os.path.join(ROOT,"iter10-train","model_v10.npz")),
}
results = {"note":"v10 Be2a35 provisional; selection held-out synthetic plus expanded94 macro/LOSO only, expanded94 partly development-set; bar DP single-observation candidate selected synthetic plus expanded94/LOSO; Africa sign corrected iter10 so pristine14 iter9 numbers superseded; pristine13 first eval frozen v9 by iter10-data; decline 0.6 totals DP; mandatory review","subsets":{}}
for sname, srows in subsets.items():
    results["subsets"][sname] = {"n": len(srows), "models": {}}
    for mname,(inf,mp) in models.items():
        model = harness.StripModel(inf, mp)
        for corner, cmap in (("manual",manual),("auto",auto)):
            for dname, decoder in decoders.items():
                recs = collect(srows, model, cmap, decoder)
                m = ev.stats(recs); m.update(ev.macro_and_loso(recs))
                results["subsets"][sname]["models"][f"{mname}_{corner}_{dname}"] = m
                print(sname,mname,corner,dname,f"exact {m['exact']}",f"pp {100*m['per_point']:.1f}%",f"corr {m['mean_corrections']:.2f}",f"decline {100*m['decline_rate']:.0f}%",f"conf-wrong {m['confident_wrong']}",f"empty {100*m['empty_accuracy']:.1f}%",f"occ {100*m['occupied_accuracy']:.1f}%",f"bar-nz {m['bar_nonzero']}",f"bar-fp {m['bar_empty_to_occupied']}",flush=True)
                if sname=="all170" and mname=="v10" and dname=="bardp":
                    with open(os.path.join(ROOT,"iter10-combined",f"per-frame-v10-bardp-{corner}-170.jsonl"),"w") as f:
                        for r in recs:
                            f.write(json.dumps({"source_id":r["source_id"],"frame":r["frame"],"pred":[int(v) for v in r["pred"]],"truth":[int(v) for v in r["truth"]]})+"\n")
json.dump(results, open(os.path.join(ROOT,"iter10-combined","metrics-v10-all170.json"),"w"), indent=1)
print("wrote metrics-v10-all170.json")
