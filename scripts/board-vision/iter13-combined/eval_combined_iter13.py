#!/usr/bin/env python3
"""Iteration 13 combined honest check.

Baseline v10 point head plus bar F2e2a275 plus bar DP vs candidate
v13 B1e2a20 point head (bar F2e2a275 frozen) plus bar DP plus bar
margin decline tau 0.55. Candidate selected on held-out synthetic
plus expanded94 macro/LOSO only; expanded94 partly development-set.
Pristine25 evaluated once here with the frozen candidate, as planned
in iter12 checkpoint; pristine38 iter13 not re-evaluated. Decline
0.6 plus tau 0.55 for candidate, mandatory review. No em dashes.
"""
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
PRISTINE25 = {"VjDNadO2Xgk","T-_1xpVOXms","OT5imaZYvG8","R5xksjxx0GY","3ghuL-KgeJY"}
PRISTINE11 = {"tFaiykSfdDc","u5WTdp-ocs8","lfNwFaHHJJA","VXyb8EFtPTQ","d9osKFbHtVA"}
all196 = [r for r in rows if r["source_id"] not in PRISTINE25]
subsets = {
 "expanded94": [r for r in rows if r["source_id"] in ev.EXPANDED_SOURCES],
 "unseen31": [r for r in rows if r["source_id"] in ev.UNSEEN_SOURCES],
 "pristine22_iter11": [r for r in rows if r["source_id"] in PRISTINE11],
 "pristine25_iter12": [r for r in rows if r["source_id"] in PRISTINE25],
 "all196": all196,
 "all221": rows,
}
print({k: len(v) for k, v in subsets.items()})
assert [len(subsets[k]) for k in ("expanded94","unseen31","pristine22_iter11","pristine25_iter12","all196","all221")] == [94,31,22,25,196,221]
auto = json.load(open(os.path.join(ROOT, "iter11-combined", "auto-corners-196.json")))
auto.update(json.load(open(os.path.join(ROOT, "iter12-data", "auto-corners-pristine-iter12.json"))))
refit_raw = json.load(open(os.path.join(ROOT,"iter8-corners","corners-refit-iter8.json")))
refit = {k: v["board_corners_px_refit_iter8"] for k,v in refit_raw.items() if isinstance(v,dict) and "board_corners_px_refit_iter8" in v}
manual = {ev.key(r): refit.get(ev.key(r), r["board_corners_px"]) for r in rows}

models = {}
for name, path in (("baseline_v10_barF2", "iter12-bar/model_bar_F2e2a275.npz"),
                   ("candidate_v13_B1e2a20_barF2_tau055", "iter13-train/model_v13_candidateB1e2a20.npz")):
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
        q = np.asarray(probs[24], dtype=float)
        top2 = np.partition(q, -2)[-2:]
        margin = float(top2.max() - top2.min())
        recs.append(dict(source_id=row["source_id"], frame=os.path.basename(row["frame_path"]),
                         pos_color=row["positive_color"], neg_color=row["negative_color"],
                         truth=harness.label_strips(row), pred=dp, raw=raw, chosen=chosen,
                         probs=probs, bar_margin=margin))
    return recs

def stats_tau(recs, tau):
    m = ev.stats(recs)
    pred = np.array([r["pred"] for r in recs]); truth = np.array([r["truth"] for r in recs])
    chosen = np.array([r["chosen"] for r in recs]); margin = np.array([r["bar_margin"] for r in recs])
    exact = ~(pred[:, :26] != truth[:, :26]).any(axis=1)
    decline = (chosen[:, :26].min(1) < 0.6) | (margin < tau)
    m["decline_rate_tau"] = float(decline.mean())
    m["confident_wrong_tau"] = int(((~decline) & ~exact).sum())
    m["accepted_exact_tau"] = int(((~decline) & exact).sum())
    m["bar_flag_rate_tau"] = float((margin < tau).mean()) if tau else 0.0
    return m

results = {"note":"baseline v10+barF2 vs candidate v13 B1e2a20+barF2+tau0.55; selection synthetic+expanded94 macro/LOSO, expanded94 partly development-set; pristine25 frozen candidate evaluated once per iter12 plan; pristine38 not re-evaluated; decline 0.6 mandatory review","subsets":{}}
cache = {}
for sname, srows in subsets.items():
    results["subsets"][sname] = {"n": len(srows), "models": {}}
    for corner, cmap in (("manual",manual),("auto",auto)):
        for mname, model in models.items():
            key = (corner, mname)
            if key not in cache:
                cache[key] = collect(rows, cmap, model)
            ids = {id(r) for r in srows}
            recs = [r for r, row in zip(cache[key], rows) if id(row) in ids]
            tau = 0.55 if mname.startswith("candidate") else 0.0
            m = stats_tau(recs, tau)
            m.update({k:v for k,v in ev.macro_and_loso(recs).items() if k!="by_source"})
            name = f"{mname}_{corner}_bardp"
            results["subsets"][sname]["models"][name] = m
            print(sname,name,f"exact {m['exact']}",f"pp {100*m['per_point']:.1f}%",f"corr {m['mean_corrections']:.2f}",f"occ {100*m['occupied_accuracy']:.1f}%",f"empty {100*m['empty_accuracy']:.1f}%",f"bar-nz {m['bar_nonzero']}",f"bar-fp {m['bar_empty_to_occupied']}",f"decline {100*m['decline_rate']:.0f}%",f"decline-tau {100*m['decline_rate_tau']:.1f}%",f"conf-wrong {m['confident_wrong']}/{m['confident_wrong_tau']}",flush=True)
            if sname=="all221" and mname.startswith("candidate"):
                with open(os.path.join(ROOT,"iter13-combined",f"per-frame-v13-bardp-{corner}-221.jsonl"),"w") as f:
                    for r in recs:
                        f.write(json.dumps({"source_id":r["source_id"],"frame":r["frame"],"pred":[int(v) for v in r["pred"]],"truth":[int(v) for v in r["truth"]],"bar_margin":r["bar_margin"]})+"\n")
json.dump(results, open(os.path.join(ROOT,"iter13-combined","metrics-v13-all221.json"),"w"), indent=1)
print("wrote metrics-v13-all221.json")
