#!/usr/bin/env python3
"""Iter16 sign verification for Cyprus d1bnF87b-co and Japan F12tRMaLh6w.
Re-examine iter15 frames local only. Labels from iter15 labels-additions.
Multiple estimators per checker: center disk median (iter15 method),
diffuse estimators excluding highlights (p25/p30 Y, trimmed median),
redness R-(G+B)/2, saturation. Per frame paired gaps. Also empty point
colors. No label changes here, evidence only. No em dashes.
"""
import json, os, statistics
import numpy as np
from PIL import Image
ROOT=os.path.expanduser("~/workspace/board-vision-sim-loop")
LAB=os.path.join(ROOT,"iter15-data/labels-additions.jsonl")
rows=[json.loads(l) for l in open(LAB) if l.strip()]
CORN={"d1bnF87b-co":[[500,18],[1552,18],[1552,1032],[500,1032]],
      "F12tRMaLh6w":[[240,88],[965,88],[965,668],[240,668]]}
def col_frac(i):
    c=38+22*i if i<6 else 188+22*(i-6); return (c-24)/288.0
def qp(q,u,v):
    top=(q[0][0]+(q[1][0]-q[0][0])*u,q[0][1]+(q[1][1]-q[0][1])*u)
    bot=(q[3][0]+(q[2][0]-q[3][0])*u,q[3][1]+(q[2][1]-q[3][1])*u)
    return (top[0]+(bot[0]-top[0])*v,top[1]+(bot[1]-top[1])*v)
def disk_stats(im,cx,cy,r):
    yy,xx=np.mgrid[-r:r+1,-r:r+1]
    m=(xx*xx+yy*yy)<=r*r
    d=im[int(round(cy))-r:int(round(cy))+r+1,int(round(cx))-r:int(round(cx))+r+1]
    if d.shape[0]!=2*r+1 or d.shape[1]!=2*r+1: return None
    d=d[m].astype(float)
    y=0.2126*d[:,0]+0.7152*d[:,1]+0.0722*d[:,2]
    med=np.median(d,axis=0)
    # diffuse: pixels below 70th pct Y (drop specular highlight)
    thr=np.percentile(y,70); dd=d[y<=thr]; yy2=y[y<=thr]
    red=d[:,0]-(d[:,1]+d[:,2])/2
    sat=(d.max(1)-d.min(1))/np.maximum(d.max(1),1)
    return dict(median_y=float(0.2126*med[0]+0.7152*med[1]+0.0722*med[2]),
      median_rgb=[float(x) for x in med],
      p25_y=float(np.percentile(y,25)), p30_y=float(np.percentile(y,30)),
      p50_y=float(np.percentile(y,50)),
      diffuse_median_y=float(np.median(yy2)),
      diffuse_median_rgb=[float(x) for x in np.median(dd,axis=0)],
      median_redness=float(np.median(red)), median_sat=float(np.median(sat)),
      frac_y_gt_150=float((y>150).mean()))
out={"iteration":16,"sources":{}}
for sid in CORN:
    srows=[r for r in rows if r["source_id"]==sid and r["status"]=="labeled"]
    r=10 if sid=="d1bnF87b-co" else 7
    per={"positive":[],"negative":[]}; per_frame={}
    empty_point=[]
    for row in srows:
        t=row["timestamp_in_video_s"]; q=CORN[sid]
        im=np.asarray(Image.open(row["frame_path"]).convert("RGB")).astype(float)
        pts=row["points"]  # points[0..11]=bottom reversed? canonical: reversed(bottom)+top
        # reconstruct top/bottom as in build: points=list(reversed(bottom))+top
        bottom=list(reversed(pts[:12])); top=pts[12:]
        fp={"positive":[],"negative":[]}
        for side,vals in (("top",top),("bottom",bottom)):
            for i,v in enumerate(vals):
                cx,cy=qp(q,col_frac(i),0.043 if side=="top" else 0.957)
                st=disk_stats(im,cx,cy,r)
                if st is None: continue
                st.update(frame=t,side=side,col=i,count=v)
                if v>0: per["positive"].append(st); fp["positive"].append(st)
                elif v<0: per["negative"].append(st); fp["negative"].append(st)
                else:
                    # empty point tip color: sample deeper along point
                    cx2,cy2=qp(q,col_frac(i),0.16 if side=="top" else 0.84)
                    st2=disk_stats(im,cx2,cy2,r)
                    if st2: st2.update(frame=t,side=side,col=i); empty_point.append(st2)
        pf={}
        for k in fp:
            pf[k]={m:round(statistics.median([s[m] for s in fp[k]]),2) if fp[k] else None
                   for m in ("median_y","p30_y","diffuse_median_y","median_redness")}
            pf[k]["n"]=len(fp[k])
        pf["gap_median_y"]=round(pf["positive"]["median_y"]-pf["negative"]["median_y"],2)
        pf["gap_p30_y"]=round(pf["positive"]["p30_y"]-pf["negative"]["p30_y"],2)
        pf["gap_diffuse_y"]=round(pf["positive"]["diffuse_median_y"]-pf["negative"]["diffuse_median_y"],2)
        per_frame[str(t)]=pf
    def agg(lst):
        a={"n":len(lst)}
        for m in ("median_y","p25_y","p30_y","p50_y","diffuse_median_y","median_redness","median_sat","frac_y_gt_150"):
            vals=[s[m] for s in lst]
            a[m]={"median":round(statistics.median(vals),2),"mean":round(statistics.mean(vals),2),
                  "min":round(min(vals),2),"max":round(max(vals),2)}
        a["median_rgb"]=[round(statistics.median([s["median_rgb"][k] for s in lst]),1) for k in range(3)]
        a["diffuse_median_rgb"]=[round(statistics.median([s["diffuse_median_rgb"][k] for s in lst]),1) for k in range(3)]
        return a
    pos,neg=agg(per["positive"]),agg(per["negative"])
    # redness separability: best threshold accuracy (negative should be redder)
    allr=[(s["median_redness"],1) for s in per["negative"]]+[(s["median_redness"],0) for s in per["positive"]]
    best=max(((sum(1 for v,c in allr if (v>thr)==bool(c))/len(allr),thr) for thr in sorted(set(v for v,_ in allr))))
    # luminance separability (positive lighter?)
    ally=[(s["median_y"],1) for s in per["positive"]]+[(s["median_y"],0) for s in per["negative"]]
    besty=max(((sum(1 for v,c in ally if (v>thr)==bool(c))/len(ally),thr) for thr in sorted(set(v for v,_ in ally))))
    ally30=[(s["p30_y"],1) for s in per["positive"]]+[(s["p30_y"],0) for s in per["negative"]]
    besty30=max(((sum(1 for v,c in ally30 if (v>thr)==bool(c))/len(ally30),thr) for thr in sorted(set(v for v,_ in ally30))))
    out["sources"][sid]={
      "positive_color":srows[0]["positive_color"],"negative_color":srows[0]["negative_color"],
      "n_frames":len(srows),"positive":pos,"negative":neg,
      "gaps_median_of_medians":{m:round(pos[m]["median"]-neg[m]["median"],2) for m in ("median_y","p25_y","p30_y","diffuse_median_y","median_redness","median_sat")},
      "per_frame":per_frame,
      "redness_threshold_accuracy_negative_redder":{"accuracy":round(best[0],3),"threshold":round(best[1],2)},
      "luminance_threshold_accuracy_positive_lighter":{"accuracy":round(besty[0],3),"threshold":round(besty[1],2)},
      "p30_luminance_threshold_accuracy_positive_lighter":{"accuracy":round(besty30[0],3),"threshold":round(besty30[1],2)},
      "empty_point_tip_samples":{"n":len(empty_point),
        "median_y_median":round(statistics.median([s["median_y"] for s in empty_point]),2) if empty_point else None,
        "median_redness_median":round(statistics.median([s["median_redness"] for s in empty_point]),2) if empty_point else None},
      "checkers":per}
    print(sid,srows[0]["positive_color"],"vs",srows[0]["negative_color"])
    for m in ("median_y","p30_y","diffuse_median_y","median_redness","median_sat"):
        print(" ",m,"pos",pos[m]["median"],"neg",neg[m]["median"],"gap",round(pos[m]["median"]-neg[m]["median"],2))
    print("  rgb pos",pos["median_rgb"],"neg",neg["median_rgb"],"diffuse rgb pos",pos["diffuse_median_rgb"],"neg",neg["diffuse_median_rgb"])
    print("  redness acc",best,"lum acc",besty,"p30 acc",besty30)
    for t,pf in per_frame.items(): print("  frame",t,"gap_med",pf["gap_median_y"],"gap_p30",pf["gap_p30_y"],"gap_diff",pf["gap_diffuse_y"])
json.dump(out,open(os.path.join(ROOT,"iter16-data/sign-verify-raw.json"),"w"),indent=1)
print("wrote sign-verify-raw.json")
