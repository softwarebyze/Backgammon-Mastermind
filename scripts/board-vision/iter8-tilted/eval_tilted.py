#!/usr/bin/env python3
"""Iter8 real tilted evaluation, v6 phase A model, totals DP, decline 0.6.
Gate threshold fixed from iter7 synthetic work: quad when detected quad
nonrectangularity > 0.009. Not tuned on these frames. First evaluation.
Methods: manual quad reference; auto rect and auto quad and gate on the
original frame (iter7 pipeline unchanged); same auto methods after 90
degree clockwise rotation for portrait frames (orientation normalization
only, same detectors and threshold). Rotated copies go to /tmp only.
Frames local only, never committed. No em dashes.
"""
import json, math, os, sys, time
os.environ.setdefault("OPENBLAS_NUM_THREADS","2"); os.environ.setdefault("OMP_NUM_THREADS","2")
import numpy as np
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,"..")
sys.path.insert(0,os.path.join(ROOT,"iter3-eval")); sys.path.insert(0,os.path.join(ROOT,"iter6-corners"))
import eval_real as E
from quad_candidates import detect_quad_candidates
GATE_THRESHOLD=0.009
rows=[json.loads(l) for l in open(os.path.join(HERE,"labels-additions.jsonl"))]
rows=[r for r in rows if r["status"]=="labeled"]
model=E.StripModel(os.path.join(ROOT,"iter6-train","sim-prototype-v6","inference_v6.py"),
                   os.path.join(ROOT,"iter6-train","model_v6.npz"))
def gate_features(quad,rect):
    q=np.array(quad,float)
    width=(np.linalg.norm(q[1]-q[0])+np.linalg.norm(q[2]-q[3]))/2
    height=(np.linalg.norm(q[3]-q[0])+np.linalg.norm(q[2]-q[1]))/2
    c=q.mean(axis=0)
    rect_q=np.array([c+[-width/2,-height/2],c+[width/2,-height/2],c+[width/2,height/2],c+[-width/2,height/2]])
    nonrect=float(np.sqrt(((q-rect_q)**2).sum(axis=1)).mean()/width)
    return {"nonrect":nonrect}
def corner_err(corners,ref):
    return float(np.sqrt(((np.array(corners,float)-np.array(ref,float))**2).sum(axis=1)).mean())
def predict(row,path,corners):
    arr=E.warp_frame(path,corners)
    probs=E.probs_to_label_space(model.predict_probs(arr),E.sign_for_row(row))
    counts,chosen=E.decode_totals_dp(probs)
    return counts,chosen
records=[]
for row in rows:
    truth=E.label_strips(row)
    variants=[("original",row["frame_path"],row["board_corners_px"])]
    if row["image_size_px"][0]<row["image_size_px"][1]:
        im=Image.open(row["frame_path"]); W,H=im.size
        rot=f"/tmp/iter8_rot_{row['source_id']}.jpg"
        im.transpose(Image.ROTATE_270).save(rot,quality=95)
        rc=[[H-1-y,x] for x,y in row["board_corners_px"]]
        variants.append(("rotated90cw",rot,rc))
    for vname,path,manual in variants:
        # manual reference once per variant (same warp content up to resampling)
        counts,chosen=predict(row,path,manual)
        records.append({"source_id":row["source_id"],"frame":os.path.basename(row["frame_path"]),
          "variant":vname,"method":"manual_quad","corners":manual,"corner_err_px":0.0,
          "pred":counts.tolist(),"truth":truth.tolist(),"chosen_prob":[round(float(x),4) for x in chosen]})
        t0=time.time()
        try:
            corners,score,info=detect_quad_candidates(path,return_info=True)
            rect=info["rect_corners"]; feats=gate_features(corners,rect)
            gate_method="quad" if feats["nonrect"]>GATE_THRESHOLD else "rect"
            print(row["source_id"],vname,"nonrect",round(feats["nonrect"],4),"gate",gate_method,
                  "origin",info.get("best_origin"),round(time.time()-t0,1),"s",flush=True)
            for method,cs in (("auto_rect",rect),("auto_quad",corners)):
                counts,chosen=predict(row,path,cs)
                records.append({"source_id":row["source_id"],"frame":os.path.basename(row["frame_path"]),
                  "variant":vname,"method":method,"corners":cs,
                  "corner_err_px":round(corner_err(cs,manual),1),
                  "features":feats,"gate_choice":gate_method,"best_origin":info.get("best_origin"),
                  "pred":counts.tolist(),"truth":truth.tolist(),
                  "chosen_prob":[round(float(x),4) for x in chosen]})
        except Exception as e:
            print(row["source_id"],vname,"DETECTOR FAIL",type(e).__name__,e,flush=True)
            records.append({"source_id":row["source_id"],"frame":os.path.basename(row["frame_path"]),
              "variant":vname,"method":"detector_failure","error":f"{type(e).__name__}: {e}"})
def agg(recs):
    n=len(recs)
    if n==0: return {"frames":0}
    exact=sum(1 for r in recs if r["pred"][:26]==r["truth"][:26])
    pp=sum(1 for r in recs for i in range(24) if r["pred"][i]==r["truth"][i])/(24*n)
    corr=sum(sum(1 for i in range(26) if r["pred"][i]!=r["truth"][i]) for r in recs)/n
    decline=sum(1 for r in recs if min(r["chosen_prob"][:26])<0.6)
    cw=sum(1 for r in recs if min(r["chosen_prob"][:26])>=0.6 and r["pred"][:26]!=r["truth"][:26])
    return {"frames":n,"exact":f"{exact}/{n}","per_point":round(pp,4),
      "mean_corrections":round(corr,2),"decline":f"{decline}/{n}","confident_wrong":cw}
summary={}
for vname in ("original","rotated90cw"):
    for method in ("manual_quad","auto_rect","auto_quad"):
        recs=[r for r in records if r.get("variant")==vname and r.get("method")==method]
        if recs: summary[f"{vname}_{method}"]=agg(recs)
    gated=[]
    for row in rows:
        cand=[r for r in records if r["source_id"]==row["source_id"] and r.get("variant")==vname
              and r.get("method") in ("auto_rect","auto_quad")]
        if cand:
            choice=cand[0]["gate_choice"]
            gated.append([r for r in cand if r["method"]=="auto_"+choice][0])
    if gated:
        summary[f"{vname}_gate_nonrect_gt_0.009"]=agg(gated)
        summary[f"{vname}_gate_choices"]={r["source_id"]:r["gate_choice"] for r in gated}
# Combined orientation-normalized view: rotated for portrait, original for landscape Set
norm=[]
for row in rows:
    v="rotated90cw" if row["image_size_px"][0]<row["image_size_px"][1] else "original"
    for method in ("manual_quad","auto_rect","auto_quad"):
        recs=[r for r in records if r["source_id"]==row["source_id"] and r.get("variant")==v and r.get("method")==method]
        norm.extend(recs)
for method in ("manual_quad","auto_rect","auto_quad"):
    summary[f"orientation_normalized_{method}"]=agg([r for r in norm if r["method"]==method])
gated=[]
for row in rows:
    v="rotated90cw" if row["image_size_px"][0]<row["image_size_px"][1] else "original"
    cand=[r for r in records if r["source_id"]==row["source_id"] and r.get("variant")==v and r.get("method") in ("auto_rect","auto_quad")]
    if cand: gated.append([r for r in cand if r["method"]=="auto_"+cand[0]["gate_choice"]][0])
summary["orientation_normalized_gate_nonrect_gt_0.009"]=agg(gated)
summary["orientation_normalized_gate_choices"]={r["source_id"]:r["gate_choice"] for r in gated}
out={"definition":"exact all 24 points plus both bar; totals DP; decline min chosen prob over 26 strips below 0.6; confident_wrong not declined and not exact; v6 phase A model_v6.npz; gate quad when detected nonrectangularity above 0.009, fixed from iter7 synthetic, not tuned on these frames; n=3 labeled real tilted frames, first evaluation",
 "summary":summary}
json.dump(out,open(os.path.join(HERE,"metrics-tilted-iter8.json"),"w"),indent=1)
with open(os.path.join(HERE,"per-frame-tilted-iter8.jsonl"),"w") as f:
    for r in records: f.write(json.dumps(r)+"\n")
print(json.dumps(out,indent=1))
for r in records:
    if "pred" in r:
        wrong=[i for i in range(26) if r["pred"][i]!=r["truth"][i]]
        print(r["source_id"],r["variant"],r["method"],"exact",not wrong,"wrong_strips",len(wrong),
              "minconf",round(min(r["chosen_prob"][:26]),3),"corner_err",r["corner_err_px"],
              "nonrect",round(r["features"]["nonrect"],4) if "features" in r else None)
