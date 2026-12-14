#!/usr/bin/env python3
"""Iteration 16 pristine sources: freeze labels, corners, sign evidence.
Labels read stack by stack from physical board only, tick grid crops.
Digital insets, clocks, score and panels not used. Positive is higher
luminance set, verified by center disk samples. Uncertain quarantined.
Canonical files not edited. Frames local only, never commit. No em dashes.
"""
import json, os, statistics, hashlib
import numpy as np
from PIL import Image
from corners import corners_for
HERE=os.path.dirname(os.path.abspath(__file__)); DATA=os.path.join(HERE,"frames-local")
CANON=os.path.expanduser("~/workspace/goals/backgammon-mastermind-board-scanner/hidden_files/data-manifest.jsonl")
def orient(tilt,notes): return {"home_board_side":"unknown","camera_tilt_deg_est":tilt,"camera_tilt_source":"visual_estimate","image_aspect":"landscape","board_rotation_deg_est":0,"near_edge":"unknown","tray_side":"both","orientation_confidence":"medium","notes":notes}
def L(top,bottom,bar=(0,0),borne=(0,0),inf=False): return dict(top=top,bottom=bottom,bar=bar,borne=borne,inf=inf)
START_TOP=[2,0,0,0,0,-5,0,-3,0,0,0,5]; START_BOT=[-2,0,0,0,0,5,0,3,0,0,0,-5]
SOURCES={
 "UH2PD4jrNbw":dict(title="2023 BGWC World Championship Main Undefeated Final Frank Frigo vs Victor Ashkenazi 19pts",channel="Ace Point Backgammon",duration_s=14091,board_type="broadcast",pos="white",neg="black",size=[1920,1080],
  appearance="green field, orange and cream points, white marble vs black marble checkers, overhead broadcast, digital inset pip counts clock and score not used",
  orient=orient(5,"overhead broadcast, fixed camera, inset and score ignored"),
  labeled={1800:L([2,0,0,0,0,0,2,-4,3,2,4,2],[0,0,0,0,0,0,-2,-2,-2,-2,-2,0],bar=(0,1)),
   2700:L([-2,0,-1,2,2,2,5,0,0,0,0,-2],[2,0,0,1,-3,0,-3,-2,-2,0,1,0]),
   4500:L([-1,0,1,0,2,0,3,-1,2,2,-1,2],[-1,-2,-1,0,-2,0,-2,-2,-2,2,0,1]),
   5400:L([-3,0,0,0,0,1,2,1,0,2,3,2],[2,0,0,0,0,-2,-2,2,-3,0,-3,-1],bar=(0,1))},
  quarantined={3600:"hand occluding bottom right stacks, mid move"}),
 "x5gqgs94pfI":dict(title="NY Metropolitan Backgammon Championship Mochy vs Dirk Schiemann",channel="Mochy Backgammon",duration_s=6227,board_type="broadcast",pos="white",neg="gray",size=[1920,1080],
  appearance="pale blue field, brown and white points, white vs gray checkers, overhead broadcast, clock score and side panels not used",
  orient=orient(5,"overhead broadcast, fixed camera, side panels ignored"),
  labeled={900:L([-2,1,-5,-2,-4,0,0,0,0,0,0,0],[3,3,2,3,1,2,0,0,0,0,0,0],borne=(0,2),inf=True),
   1800:L([0,0,0,-1,-2,-1,0,0,0,0,0,0],[0,1,1,2,1,0,0,0,0,0,0,0],borne=(10,11),inf=True),
   3600:L([-1,0,0,0,-3,-4,0,-3,0,2,-2,0],[0,0,2,2,2,2,0,2,-2,3,0,0]),
   5400:L([1,0,0,0,0,-5,-1,-2,0,0,0,4],[-1,0,0,0,-1,5,0,3,0,0,1,-5],bar=(1,0))},
  quarantined={2700:"hand holding a checker at bottom right, mid move",4500:"arm occluding top and bottom left stacks"}),
 "PEae5vcHUVQ":dict(title="D5 S1 California State Backgammon Championship Finals",channel="U.S. Backgammon Federation - USBGF",duration_s=32490,board_type="broadcast",pos="white",neg="blue",size=[1920,1080],
  appearance="dark navy field, blue and white points, white vs bright blue checkers, overhead broadcast, clock score and side panels not used, two matches in one video with same board and framing",
  orient=orient(5,"overhead broadcast, fixed camera, side panels ignored"),
  labeled={1800:L([-2,0,3,-3,-2,-2,2,-4,0,0,-2,0],[0,0,0,3,2,2,2,0,0,0,1,0],borne=(0,0)),
   2700:L([0,1,0,1,-2,-5,0,-2,0,0,0,4],[-1,2,0,0,2,3,-2,2,0,0,0,-3]),
   10800:L([1,1,0,-2,0,-4,0,-2,0,0,-1,4],[-1,-1,2,0,0,4,0,2,1,0,0,-4])},
  quarantined={900:"title card, no board",3600:"arm occluding top and bottom stacks",5400:"hand occluding bar and bottom center, borne off counts not forced",7200:"arm occluding left half stacks, mid move"}),
 "SmsumI_BMJg":dict(title="Backgammon World Championship 2024 7500 High Roller FINAL",channel="Backgammon Galaxy",duration_s=8513,board_type="broadcast",pos="white",neg="dark blue",size=[1920,1080],
  appearance="bright blue field with pale blue points, white vs dark blue checkers, overhead broadcast, clock score and side panels not used",
  orient=orient(5,"overhead broadcast, fixed camera, side panels ignored"),
  labeled={900:L([-1,0,0,0,0,-2,-2,-2,-2,-2,0,0],[0,0,0,0,2,0,3,1,-2,3,-2,6]),
   1800:L([4,0,-2,0,-2,-2,-4,-2,-2,2,0,1],[-1,0,0,0,2,0,3,3,0,0,0,0]),
   2700:L([0,0,0,-1,-3,0,-5,0,0,0,0,2],[-4,1,0,0,3,2,5,2,0,0,0,-2]),
   4500:L([2,0,2,-3,-3,0,-3,0,2,0,-2,1],[-2,0,0,0,0,0,3,2,2,1,-1,-1]),
   5400:L([3,-2,0,0,-3,0,-5,0,0,1,0,1],[-4,0,-1,0,2,2,4,0,0,2,0,0]),
   7200:L([3,0,0,-1,-4,0,-2,-2,-2,0,0,1],[-2,0,0,0,2,0,3,3,2,-2,0,0],bar=(1,0))},
  quarantined={3600:"tall overlapping dark blue stacks at top right, count ambiguous"}),
 "Bgz6XBoNRcQ":dict(title="Womens World Championship 2024 CHAMPIONSHIP FINAL Live Stream 1",channel="Backgammon Galaxy",duration_s=8754,board_type="broadcast",pos="cream",neg="red",size=[1920,1080],
  appearance="black field, green and yellow points, cream vs red marble checkers, overhead broadcast, digital inset analysis clock and score not used",
  orient=orient(5,"overhead broadcast, fixed camera, inset and score ignored"),
  labeled={3600:L([3,-2,0,0,0,-2,-2,2,1,-2,0,-2],[-3,0,0,0,3,-2,2,3,0,1,0,0]),
   4500:L([0,0,0,0,0,0,0,0,0,0,0,-1],[0,0,0,0,0,0,4,3,2,2,2,2],borne=(0,14),inf=True),
   5400:L([0,0,0,0,0,-5,2,-3,0,-1,0,2],[0,0,-2,0,0,5,4,2,0,0,0,-4])},
  quarantined={900:"hand occluding bottom left stacks, mid move",1800:"tall overlapping red stacks at top right, count ambiguous",2700:"hand occluding top center stacks, mid move",7200:"arm occluding right half and bar"}),
}
def effective_lab(src,lab):
    if not src.get("flip"): return lab
    return dict(top=[-v for v in lab["top"]],bottom=[-v for v in lab["bottom"]],bar=(lab["bar"][1],lab["bar"][0]),borne=(lab["borne"][1],lab["borne"][0]),inf=lab["inf"])
def frame_path(sid,t): return os.path.join(DATA,sid,"frame_%05ds.jpg"%t)
def col_frac(i):
    c=38+22*i if i<6 else 188+22*(i-6); return (c-24)/288.0
def quad_point(q,u,v):
    top=(q[0][0]+(q[1][0]-q[0][0])*u,q[0][1]+(q[1][1]-q[0][1])*u)
    bot=(q[3][0]+(q[2][0]-q[3][0])*u,q[3][1]+(q[2][1]-q[3][1])*u)
    return (top[0]+(bot[0]-top[0])*v,top[1]+(bot[1]-top[1])*v)
def sign_evidence(sid,src):
    pos_y,neg_y,pos_rgb,neg_rgb=[],[],[],[]; per_frame={}
    r=10 if src["size"][0]>=1920 else 7
    for t,lab0 in sorted(src["labeled"].items()):
        lab=effective_lab(src,lab0); q=corners_for(sid,t); im=np.asarray(Image.open(frame_path(sid,t)).convert("RGB")).astype(float); fp,fn=[],[]
        for side,vals in (("top",lab["top"]),("bottom",lab["bottom"])):
            for i,v in enumerate(vals):
                if v==0: continue
                cx,cy=quad_point(q,col_frac(i),0.043 if side=="top" else 0.957)
                disk=im[int(cy)-r:int(cy)+r+1,int(cx)-r:int(cx)+r+1]
                yy,xx=np.mgrid[-r:r+1,-r:r+1]; disk=disk[(xx*xx+yy*yy)<=r*r]
                med=np.median(disk,axis=0); y709=float(0.2126*med[0]+0.7152*med[1]+0.0722*med[2])
                if v>0: pos_y.append(y709);pos_rgb.append(med.tolist());fp.append(round(y709,1))
                else: neg_y.append(y709);neg_rgb.append(med.tolist());fn.append(round(y709,1))
        per_frame[str(t)]={"positive_y709":fp,"negative_y709":fn}
    def stats(ys,rgbs): return {"n_checkers_sampled":len(ys),"median_y709":round(statistics.median(ys),2),"mean_y709":round(statistics.mean(ys),2),"min_y709":round(min(ys),2),"max_y709":round(max(ys),2),"median_rgb":[round(float(np.median([c[k] for c in rgbs])),1) for k in range(3)]}
    ev={"source_id":sid,"positive_color":src["pos"],"negative_color":src["neg"],"method":"median RGB of center disk (radius %dpx) on first checker of every occupied point in every labeled frame, bilinear quad position, Rec709 Y"%r,"positive":stats(pos_y,pos_rgb),"negative":stats(neg_y,neg_rgb),"per_frame":per_frame}
    ev["median_gap_y709"]=round(ev["positive"]["median_y709"]-ev["negative"]["median_y709"],2); ev["positive_is_lighter"]=ev["median_gap_y709"]>0
    assert ev["positive_is_lighter"],(sid,ev); return ev
def main():
    canon=set()
    for line in open(CANON):
        if line.strip(): canon.add(json.loads(line)["source_id"])
    for sid in SOURCES: assert sid not in canon,sid
    for sid,src in SOURCES.items():
        on_disk={int(fn[6:11]) for fn in os.listdir(os.path.join(DATA,sid))}
        accounted=set(src["labeled"])|set(src["quarantined"])
        assert on_disk==accounted,(sid,sorted(on_disk-accounted),sorted(accounted-on_disk))
    evidence={};label_rows=[];manifest_rows=[]
    for sid,src in SOURCES.items():
        ev=sign_evidence(sid,src);evidence[sid]=ev
        sign_note=(", %s is the higher luminance set by per-checker center sample (median Y709 %.1f, n=%d, vs %s %.1f, n=%d)"%(src["pos"],ev["positive"]["median_y709"],ev["positive"]["n_checkers_sampled"],src["neg"],ev["negative"]["median_y709"],ev["negative"]["n_checkers_sampled"]))
        manifest_rows.append({"source_id":sid,"kind":"source","url":"https://www.youtube.com/watch?v="+sid,"title":src["title"],"channel":src["channel"],"license":"unknown, local eval only","board_type":src["board_type"],"usability_notes":("new pristine source iter16, physical board, "+src["appearance"]+sign_note+", labels from physical board only, insets clocks score and analysis not used, held out, training workers must not use this source"),"local_path":os.path.join(DATA,sid),"duration_s":src["duration_s"]})
        for t,lab0 in sorted(src["labeled"].items()):
            lab=effective_lab(src,lab0); path=frame_path(sid,t); points=list(reversed(lab["bottom"]))+list(lab["top"])
            pos_total=sum(v for v in points if v>0)+lab["bar"][0]+lab["borne"][0]
            neg_total=sum(-v for v in points if v<0)+lab["bar"][1]+lab["borne"][1]
            assert (pos_total,neg_total)==(15,15),(sid,t,pos_total,neg_total)
            label_rows.append({"status":"labeled","source_id":sid,"frame_path":path,"timestamp_in_video_s":t,"positive_color":src["pos"],"negative_color":src["neg"],"points":points,"bar":{"positive":lab["bar"][0],"negative":lab["bar"][1]},"borne_off":{"positive":lab["borne"][0],"negative":lab["borne"][1]},"borne_off_inferred":lab["inf"],"totals_check":{"positive":15,"negative":15},"board_corners_px":corners_for(sid,t),"tray_side":"both","image_size_px":src["size"],"iteration":16,"board_orientation":src["orient"],"notes":"iter16 pristine held out, manual inner field corners from tick grid overlay, positive is higher luminance set, sign evidence in sign-evidence-iter16.json, training workers must not use","positive_is_lighter":True})
            manifest_rows.append({"source_id":sid,"kind":"frame","url":"https://www.youtube.com/watch?v=%s&t=%ds"%(sid,t),"timestamp_in_video_s":t,"license":"unknown, local eval only","board_type":src["board_type"],"usability_notes":"labeled","local_path":path})
        for t,reason in sorted(src["quarantined"].items()):
            path=frame_path(sid,t)
            label_rows.append({"status":"quarantined","source_id":sid,"frame_path":path,"timestamp_in_video_s":t,"iteration":16,"reason":reason,"board_orientation":src["orient"]})
            manifest_rows.append({"source_id":sid,"kind":"frame","url":"https://www.youtube.com/watch?v=%s&t=%ds"%(sid,t),"timestamp_in_video_s":t,"license":"unknown, local eval only","board_type":src["board_type"],"usability_notes":"quarantined","local_path":path})
    with open(os.path.join(HERE,"labels-additions.jsonl"),"w") as f:
        for r in label_rows: f.write(json.dumps(r,ensure_ascii=False)+"\n")
    with open(os.path.join(HERE,"manifest-additions.jsonl"),"w") as f:
        for r in manifest_rows: f.write(json.dumps(r,ensure_ascii=False)+"\n")
    with open(os.path.join(HERE,"sign-evidence-iter16.json"),"w") as f:
        json.dump({"iteration":16,"convention":"positive_is_lighter, positive is the higher luminance checker set","sources":evidence},f,indent=2,ensure_ascii=False)
    print("labeled",sum(1 for r in label_rows if r["status"]=="labeled"),"quarantined",sum(1 for r in label_rows if r["status"]=="quarantined"),"sources",len(SOURCES))
    for sid,ev in evidence.items(): print(sid,ev["positive_color"],ev["positive"]["median_y709"],"vs",ev["negative_color"],ev["negative"]["median_y709"],"gap",ev["median_gap_y709"],"pos_range",ev["positive"]["min_y709"],ev["positive"]["max_y709"],"neg_range",ev["negative"]["min_y709"],ev["negative"]["max_y709"])
    for fn in ["labels-additions.jsonl","manifest-additions.jsonl","sign-evidence-iter16.json","corners.py"]:
        print(fn,hashlib.md5(open(os.path.join(HERE,fn),"rb").read()).hexdigest())
if __name__=="__main__": main()
