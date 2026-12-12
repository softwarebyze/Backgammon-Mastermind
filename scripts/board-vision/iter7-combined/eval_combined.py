#!/usr/bin/env python3
"""Iteration 7 combined aggregation from per-frame files. v6 remains final model (v7 not adopted)."""
import json, collections
B="/home/hatch/workspace/board-vision-sim-loop"
def load(p): return [json.loads(l) for l in open(p)]
def agg(rows):
    n=len(rows)
    exact=sum(1 for r in rows if r["pred"][:26]==r["truth"][:26])
    pp=sum(1 for r in rows for i in range(24) if r["pred"][i]==r["truth"][i])/(24*n)
    corr=sum(len(r["wrong_strips26"]) for r in rows)/n
    decline=sum(1 for r in rows if min(r["chosen_prob"])<0.6)/n
    cw=sum(1 for r in rows if min(r["chosen_prob"])>=0.6 and r["pred"][:26]!=r["truth"][:26])
    return {"frames":n,"exact":f"{exact}/{n}","per_point":round(pp,4),"mean_corrections":round(corr,2),
            "decline_rate":round(decline,4),"confident_wrong":cw,
            "sources":len({r["source_id"] for r in rows})}
auto108=load(f"{B}/iter6-combined/per-frame-v6-auto-108.jsonl")
man108=load(f"{B}/iter6-combined/per-frame-v6-manual_refit-108.jsonl")
pristine_src={"n4vUXc_UE6k","QpmQhMLfMMA","GmqfY2a1qjU","bPJNa7LZCIc"}
exp93_auto=[r for r in auto108 if r["source_id"] not in pristine_src]
exp93_man=[r for r in man108 if r["source_id"] not in pristine_src]
pri15_auto=[r for r in auto108 if r["source_id"] in pristine_src]
pri15_man=load(f"{B}/iter7-corners/per-frame-pristine15-v6-refit_manual.jsonl")
new16_auto=load(f"{B}/iter7-data/per-frame-pristine-iter7-v6-auto.jsonl")
new16_man=load(f"{B}/iter7-data/per-frame-pristine-iter7-v6-manual_inner_field.jsonl")
out={
 "definition":"exact all 24 points + both bar; totals DP; decline min chosen prob <0.6; v6 phase A final, v7 candidate not adopted",
 "caveats":"expanded93 development-set in part (auto corner weights and v6 phase selected on orig77); pristine15 refit corners measured iter7, not tuned on; new16 first evaluation after labeling freeze, not used for training/tuning/selection; new16 manual corners rough, one source bounds checker centers",
 "v6_expanded93_manual_refit":agg(exp93_man),
 "v6_expanded93_auto":agg(exp93_auto),
 "v6_pristine15_manual_refit_iter7":agg(pri15_man),
 "v6_pristine15_auto":agg(pri15_auto),
 "v6_new_pristine16_manual":agg(new16_man),
 "v6_new_pristine16_auto_first_eval":agg(new16_auto),
 "v6_all124_manual":agg(exp93_man+pri15_man+new16_man),
 "v6_all124_auto":agg(exp93_auto+pri15_auto+new16_auto),
 "v6_unseen31_auto_pristine15_plus_new16":agg(pri15_auto+new16_auto),
}
json.dump(out,open(f"{B}/iter7-combined/metrics-combined-iter7.json","w"),indent=1)
print(json.dumps(out,indent=1))
