#!/usr/bin/env python3
"""Iteration 11 combined eval. V10 plus bar DP vs plus C_dy bar shift
averaging, on all196 (170 old plus pristine22 iter11 plus tilted4
iter11 corners). V11 training candidates rejected by worker 1 on
pre-registered exact guardrail, not evaluated on honest cells.
C_dy selected on synthetic plus expanded94 macro/LOSO only;
expanded94 partly development-set; pristine/unseen/additions are
honest report cells here. Decline 0.6, mandatory review.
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
bc = load("bar_common", os.path.join(ROOT, "iter11-bar", "bar_common.py"))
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
 "all170_old": [r for r in rows if r["source_id"] not in PRISTINE11 and r["source_id"] not in TILTED11],
 "all196": rows,
}
print({k: len(v) for k, v in subsets.items()})
assert [len(subsets[k]) for k in ("expanded94","unseen31","additions18","pristine14_iter9_corrected","pristine13_iter10","pristine22_iter11","tilted4_iter11","all170_old","all196")] == [94,31,18,14,13,22,4,170,196]
auto = {}
for name in ("iter6-combined/auto-corners-108.json","iter7-data/auto-corners-pristine-iter7.json","iter9-data/auto-corners-pristine-iter9.json","iter10-data/auto-corners-pristine-iter10.json","iter11-data/auto-corners-pristine-iter11.json"):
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
    json.dump(auto, open(os.path.join(ROOT,"iter11-combined","auto-corners-196.json"),"w"))

model = harness.StripModel(os.path.join(ROOT,"iter10-train","sim-prototype-v10","inference_v10.py"),
                           os.path.join(ROOT,"iter10-train","model_v10.npz"))
I = model.module; params = model.params
def probs_for(arr, shift):
    feats = I.extract_features(arr)
    probs = I.forward(params["point"], feats)
    q = bc.bar_q(params["bar"], feats[24:26][None], shift)[0]
    probs[24:26] = q
    return I.apply_temperature(probs).astype(np.float64)

def collect(rows_, corners_map, shift):
    recs = []
    for row in rows_:
        arr = harness.warp_frame(row["frame_path"], corners_map[ev.key(row)])
        sign = 1 if row.get("positive_is_lighter", True) else -1
        probs = harness.probs_to_label_space(probs_for(arr, shift), sign)
        dp, chosen = bar.decode_totals_dp_bar(probs, bar.CANDIDATE_CONFIG)
        raw, _ = harness.decode_raw(probs)
        recs.append(dict(source_id=row["source_id"], frame=os.path.basename(row["frame_path"]),
                         pos_color=row["positive_color"], neg_color=row["negative_color"],
                         truth=harness.label_strips(row), pred=dp, raw=raw, chosen=chosen, probs=probs))
    return recs

results = {"note":"v10 plus bar DP gamma2 vs plus C_dy shift averaging; C_dy selected synthetic plus expanded94 macro/LOSO, expanded94 partly development-set; pristine22 first eval frozen v10 bardp by iter11-data, C_dy honest check here; v11 train candidates rejected, honest cells not spent; decline 0.6 mandatory review","subsets":{}}
for sname, srows in subsets.items():
    results["subsets"][sname] = {"n": len(srows), "models": {}}
    for corner, cmap in (("manual",manual),("auto",auto)):
        for shift in ("none","C_dy"):
            recs = collect(srows, cmap, shift)
            m = ev.stats(recs); m.update({k:v for k,v in ev.macro_and_loso(recs).items() if k!="by_source"})
            name = f"v10_{corner}_bardp" + ("_cdy" if shift=="C_dy" else "")
            results["subsets"][sname]["models"][name] = m
            print(sname,name,f"exact {m['exact']}",f"pp {100*m['per_point']:.1f}%",f"corr {m['mean_corrections']:.2f}",f"occ {100*m['occupied_accuracy']:.1f}%",f"empty {100*m['empty_accuracy']:.1f}%",f"bar-nz {m['bar_nonzero']}",f"bar-fp {m['bar_empty_to_occupied']}",f"decline {100*m['decline_rate']:.0f}%",f"conf-wrong {m['confident_wrong']}",flush=True)
            if sname=="all196" and shift=="C_dy":
                with open(os.path.join(ROOT,"iter11-combined",f"per-frame-v10-bardp-cdy-{corner}-196.jsonl"),"w") as f:
                    for r in recs:
                        f.write(json.dumps({"source_id":r["source_id"],"frame":r["frame"],"pred":[int(v) for v in r["pred"]],"truth":[int(v) for v in r["truth"]]})+"\n")
json.dump(results, open(os.path.join(ROOT,"iter11-combined","metrics-v11-all196.json"),"w"), indent=1)
print("wrote metrics-v11-all196.json")
