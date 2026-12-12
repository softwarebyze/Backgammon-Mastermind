#!/usr/bin/env python3
"""Iteration 12 combined honest check. V10 plus bar DP vs v10 point
head plus retrained bar head F2e2a275 plus bar DP, on all196.
F2e2a275 selected on synthetic plus expanded94 macro/LOSO only;
expanded94 partly development-set; pristine/unseen/additions are
honest report cells here. Pristine25 iter12 not evaluated with the
candidate, preserving first-eval honesty. V12 train candidates
rejected, honest cells not spent. Decline 0.6, mandatory review.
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
import numpy as np
LABELS = os.path.expanduser("~/workspace/goals/backgammon-mastermind-board-scanner/hidden_files/real-eval-labels.jsonl")
rows = harness.load_labels(LABELS)
PRISTINE9 = {"XiqTdC_CG4M","oM9nZr1YBNg","VX8xf8BKN-w","qmzJObOuKb4"}
PRISTINE10 = {"XQmuMnjjR90","ZkEgDExAYUs","qqtPfwSsb0c","iNxNg_PUlDU"}
PRISTINE11 = {"tFaiykSfdDc","u5WTdp-ocs8","lfNwFaHHJJA","VXyb8EFtPTQ","d9osKFbHtVA"}
TILTED11 = {"wiki-293614687","wiki-001","wiki-49543113023","wiki-board-jpg"}
subsets = {
 "expanded94": [r for r in rows if r["source_id"] in ev.EXPANDED_SOURCES],
 "unseen31": [r for r in rows if r["source_id"] in ev.UNSEEN_SOURCES],
 "additions18": [r for r in rows if r["source_id"] not in ev.KNOWN_SOURCES and r["source_id"] not in PRISTINE9 and r["source_id"] not in PRISTINE10 and r["source_id"] not in PRISTINE11 and r["source_id"] not in TILTED11],
 "pristine14_iter9_corrected": [r for r in rows if r["source_id"] in PRISTINE9],
 "pristine13_iter10": [r for r in rows if r["source_id"] in PRISTINE10],
 "pristine22_iter11": [r for r in rows if r["source_id"] in PRISTINE11],
 "tilted4_iter11": [r for r in rows if r["source_id"] in TILTED11],
 "all196": rows,
}
print({k: len(v) for k, v in subsets.items()})
assert [len(subsets[k]) for k in ("expanded94","unseen31","additions18","pristine14_iter9_corrected","pristine13_iter10","pristine22_iter11","tilted4_iter11","all196")] == [94,31,18,14,13,22,4,196]
auto = json.load(open(os.path.join(ROOT, "iter11-combined", "auto-corners-196.json")))
refit_raw = json.load(open(os.path.join(ROOT,"iter8-corners","corners-refit-iter8.json")))
refit = {k: v["board_corners_px_refit_iter8"] for k,v in refit_raw.items() if isinstance(v,dict) and "board_corners_px_refit_iter8" in v}
manual = {ev.key(r): refit.get(ev.key(r), r["board_corners_px"]) for r in rows}

models = {}
for name, path in (("v10", "iter10-train/model_v10.npz"),
                   ("barF2", "iter12-bar/model_bar_F2e2a275.npz")):
    models[name] = harness.StripModel(
        os.path.join(ROOT,"iter10-train","sim-prototype-v10","inference_v10.py"),
        os.path.join(ROOT, path))

def collect(rows_, corners_map, model):
    recs = []
    for row in rows_:
        arr = harness.warp_frame(row["frame_path"], corners_map[ev.key(row)])
        sign = 1 if row.get("positive_is_lighter", True) else -1
        probs = harness.probs_to_label_space(model.predict_probs(arr), sign)
        dp, chosen = bar.decode_totals_dp_bar(probs, bar.CANDIDATE_CONFIG)
        raw, _ = harness.decode_raw(probs)
        recs.append(dict(source_id=row["source_id"], frame=os.path.basename(row["frame_path"]),
                         pos_color=row["positive_color"], neg_color=row["negative_color"],
                         truth=harness.label_strips(row), pred=dp, raw=raw, chosen=chosen, probs=probs))
    return recs

results = {"note":"v10 plus bar DP gamma2 vs bar head F2e2a275 plus bar DP; F2 selected synthetic plus expanded94 macro/LOSO, expanded94 partly development-set; pristine25 iter12 candidate not evaluated; v12 train candidates rejected honest cells not spent; decline 0.6 mandatory review","subsets":{}}
for sname, srows in subsets.items():
    results["subsets"][sname] = {"n": len(srows), "models": {}}
    for corner, cmap in (("manual",manual),("auto",auto)):
        for mname, model in models.items():
            recs = collect(srows, cmap, model)
            m = ev.stats(recs); m.update({k:v for k,v in ev.macro_and_loso(recs).items() if k!="by_source"})
            name = f"{mname}_{corner}_bardp"
            results["subsets"][sname]["models"][name] = m
            print(sname,name,f"exact {m['exact']}",f"pp {100*m['per_point']:.1f}%",f"corr {m['mean_corrections']:.2f}",f"occ {100*m['occupied_accuracy']:.1f}%",f"empty {100*m['empty_accuracy']:.1f}%",f"bar-nz {m['bar_nonzero']}",f"bar-fp {m['bar_empty_to_occupied']}",f"decline {100*m['decline_rate']:.0f}%",f"conf-wrong {m['confident_wrong']}",flush=True)
            if sname=="all196" and mname=="barF2":
                with open(os.path.join(ROOT,"iter12-combined",f"per-frame-barF2-bardp-{corner}-196.jsonl"),"w") as f:
                    for r in recs:
                        f.write(json.dumps({"source_id":r["source_id"],"frame":r["frame"],"pred":[int(v) for v in r["pred"]],"truth":[int(v) for v in r["truth"]]})+"\n")
json.dump(results, open(os.path.join(ROOT,"iter12-combined","metrics-v12-all196.json"),"w"), indent=1)
print("wrote metrics-v12-all196.json")
