#!/usr/bin/env python3
"""Iteration 12 pristine sources: freeze labels, corners, sign evidence.

Labels read stack by stack from the physical board only, using tick grid
crops in overlays/. Digital insets, clocks, score, pip counts and move
lists were not used. Positive is the higher luminance checker set in
every source, verified by per-checker center disk samples (Rec709 Y) on
the first checker of every occupied point in every labeled frame, with
bilinear quad interpolation so the tilted London board is sampled on its
manual quad. Uncertain frames are quarantined, never guessed. Canonical
files are not edited. Proposed additions are separate files for
coordinator merge. Downloaded frames stay local under data/ and must
never be committed or redistributed. No em dashes.
"""
import json, os, statistics
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.expanduser("~/workspace/board-vision-sim-loop/data")
CANON_MANIFEST = os.path.expanduser(
    "~/workspace/goals/backgammon-mastermind-board-scanner/hidden_files/data-manifest.jsonl")

def orient(tilt, notes):
    return {"home_board_side": "unknown", "camera_tilt_deg_est": tilt,
            "camera_tilt_source": "visual_estimate", "image_aspect": "landscape",
            "board_rotation_deg_est": 0, "near_edge": "unknown", "tray_side": "both",
            "orientation_confidence": "medium", "notes": notes}

# top: points 13..24 left to right. bottom: points 12..1 left to right.
# bar and borne: (positive, negative). inf flags borne by remainder.
SOURCES = {
 "T-_1xpVOXms": dict(
  title="World Team Championship - Venice 2022 - Final - Italy vs Japan - Edmond Mezini vs Kazuki Yokota",
  channel="World Backgammon Federation (Venice 2022 stream)", duration_s=8389,
  pos="white", neg="black", size=[1920,1080],
  corners=[[318,42],[1328,42],[1328,990],[318,990]],
  appearance="cream field, red and black points, white vs black checkers with silver rims, black frame, Venice reserve source probed unlabeled in iter11",
  orient=orient(5,"overhead broadcast, fixed camera"),
  labeled={
   1200: dict(top=[0,1,1,0,-2,-3,2,-2,0,0,0,3], bottom=[0,0,-2,2,-1,2,0,2,1,0,1,-4], bar=(0,1), borne=(0,0), inf=False),
   1800: dict(top=[0,-2,-2,-2,-1,-2,3,0,0,0,0,0], bottom=[0,0,2,2,-3,3,3,0,2,0,0,-3], bar=(0,0), borne=(0,0), inf=False),
   2400: dict(top=[2,0,0,0,0,-5,0,0,-3,0,-1,5], bottom=[1,-1,0,0,0,5,-1,2,0,0,0,-4], bar=(0,0), borne=(0,0), inf=False),
   3000: dict(top=[0,-2,0,-2,-2,-3,-1,-2,-1,0,0,0], bottom=[3,3,0,2,-2,3,2,0,0,2,0,0], bar=(0,0), borne=(0,0), inf=False),
   6600: dict(top=[0,0,0,-2,0,-5,-2,-2,0,0,0,0], bottom=[-2,-1,5,3,0,4,0,2,0,0,0,1], bar=(0,1), borne=(0,0), inf=False),
   7800: dict(top=[2,0,-4,-3,-1,-2,0,0,0,0,0,1], bottom=[2,2,2,2,2,1,0,0,0,0,1,0], bar=(0,0), borne=(0,5), inf=True),
  },
  quarantined={4200:"notebook occluding top left stacks",5400:"hand moving a checker at top left, mid move"}),
 "VjDNadO2Xgk": dict(
  title="28e Championnat de France - Journee 3, Demi-Finale et Finale",
  channel="Federation Francaise de Backgammon", duration_s=23976,
  pos="white", neg="black", size=[1920,1080],
  corners=[[300,118],[1262,118],[1262,958],[300,958]],
  appearance="teal green field, white and black points, printed Backgammon.com logos, pearl white vs dark marbled grey black checkers",
  orient=orient(5,"overhead broadcast, fixed camera"),
  labeled={
   3600: dict(top=[5,0,0,0,-3,0,-5,0,0,0,0,2], bottom=[-5,0,0,0,3,0,5,0,0,0,0,-2], bar=(0,0), borne=(0,0), inf=False),
   8100: dict(top=[5,0,0,-4,-5,0,-4,0,-2,0,0,2], bottom=[0,0,0,0,3,0,5,0,0,0,0,0], bar=(0,0), borne=(0,0), inf=False),
   19800: dict(top=[5,0,0,0,-3,0,-5,0,0,0,0,2], bottom=[-5,0,0,0,2,0,4,2,0,0,0,-2], bar=(0,0), borne=(0,0), inf=False),
  },
  quarantined={1800:"hand blur occluding bottom right stacks",5400:"arm occluding top right stacks",
   6000:"hand moving a checker at top center, mid move",7200:"hand occluding bottom left stacks",
   9000:"paper occluding center and bar, borne off split ambiguous",12600:"room shot, no board",
   16200:"hand occluding top left stack",17100:"hand occluding top center stacks",
   18000:"hand moving a checker at top left, mid move",20700:"hand occluding bottom right stacks",
   21600:"arm occluding right half stacks",23400:"room shot, no board"}),
 "OT5imaZYvG8": dict(
  title="Gibraltar Backgammon Championship 2020 - Semi Finals & Final",
  channel="Gibraltar Backgammon Championship", duration_s=29908,
  pos="white", neg="red", size=[1920,1080],
  corners=[[315,185],[1150,185],[1150,885],[315,885]],
  corner_overrides={18000:[[318,158],[1142,158],[1142,842],[318,842]],
                    27000:[[318,158],[1142,158],[1142,842],[318,842]]},
  appearance="grey field, red and black points, printed Gibraltar Backgammon logos, pearl white vs red marbled checkers, two fixed framings by match segment",
  orient=orient(5,"overhead broadcast, fixed camera per segment"),
  labeled={
   1800: dict(top=[0,1,0,0,1,0,0,0,0,0,0,0], bottom=[0,0,-2,-1,-1,-1,0,0,0,0,0,0], bar=(0,0), borne=(13,10), inf=True),
   5400: dict(top=[-1,0,1,0,0,5,4,2,0,0,0,-4], bottom=[1,-2,-2,0,-2,-3,2,0,0,-1,0,0], bar=(0,0), borne=(0,0), inf=False),
   9000: dict(top=[0,2,2,2,3,3,0,0,0,0,0,-2], bottom=[-1,-1,2,-3,-2,-2,-2,-2,0,0,0,0], bar=(0,0), borne=(1,0), inf=True),
   18000: dict(top=[-1,0,2,2,-2,3,3,-2,2,2,0,0], bottom=[0,-1,-2,0,-2,-2,-3,0,0,1,0,0], bar=(0,0), borne=(0,0), inf=False),
   27000: dict(top=[0,2,2,1,2,2,0,0,0,-2,0,0], bottom=[0,2,-3,0,-2,-5,0,0,0,0,0,4], bar=(0,0), borne=(0,3), inf=True),
  },
  quarantined={3600:"scenic break shot, no board",7200:"hand occluding top left stacks",
   12600:"title card, no board",16200:"cup and hand occluding bottom right stack",
   21600:"arm occluding top right and center stacks",23400:"hand occluding center stacks"}),
 "R5xksjxx0GY": dict(
  title="Bucharest Backgammon Open - 2026",
  channel="BG Academy", duration_s=3595,
  pos="white", neg="brown", size=[1280,720],
  corners=[[295,105],[875,105],[875,665],[295,665]],
  appearance="tan field, red and brown points, pearl white vs dark brown black marbled checkers, crocodile texture frame",
  orient=orient(5,"overhead broadcast, fixed camera"),
  labeled={
   300: dict(top=[2,0,0,0,0,0,-2,-3,-2,-2,-2,2], bottom=[0,0,0,0,2,2,3,2,-4,2,0,0], bar=(0,0), borne=(0,0), inf=False),
   600: dict(top=[0,0,0,-1,2,0,0,-2,-3,-2,-3,-2], bottom=[-2,0,0,0,0,0,0,3,2,3,3,2], bar=(0,0), borne=(0,0), inf=False),
   1500: dict(top=[2,-2,0,0,0,0,-4,-2,2,-2,-3,-2], bottom=[0,0,0,0,0,2,3,2,2,0,2,0], bar=(0,0), borne=(0,0), inf=False),
   2100: dict(top=[0,0,0,0,0,0,-1,-4,-3,-1,-2,-4], bottom=[0,0,0,0,0,0,0,3,2,5,2,3], bar=(0,0), borne=(0,0), inf=False),
   3000: dict(top=[3,0,0,0,0,0,-2,-2,-3,-2,-1,0], bottom=[-2,0,3,0,2,0,3,-2,2,0,2,-1], bar=(0,0), borne=(0,0), inf=False),
  },
  quarantined={900:"hand blur occluding bottom center stacks",1200:"arm occluding center stacks, mid move",
   1800:"arm occluding left half, mid move",2400:"hand and cup occluding bottom right stack",
   3300:"hand blur occluding top left stack"}),
 "3ghuL-KgeJY": dict(
  title="The London Tournament Players' Championship 2025 FINAL: David Brown v Anna Price",
  channel="The UK Backgammon Federation", duration_s=4626,
  pos="white", neg="black", size=[1280,720],
  corners=[[272,100],[882,90],[888,645],[258,638]],
  appearance="dark green black field, cream points, white vs black checkers with pale rims, wide angle tilted overhead with barrel distortion, manual quad corners",
  orient=orient(15,"wide angle tilted overhead, barrel distortion, manual quad corners, position reconciles to 15 and 15 on every labeled frame"),
  labeled={
   600: dict(top=[3,1,0,-1,-2,0,-3,-2,2,-2,0,0], bottom=[-4,0,2,0,0,0,5,2,0,0,0,-1], bar=(0,0), borne=(0,0), inf=False),
   1200: dict(top=[5,0,0,0,-4,0,-5,0,0,0,0,2], bottom=[-4,0,0,0,3,0,3,2,0,0,-1,-1], bar=(0,0), borne=(0,0), inf=False),
   1800: dict(top=[4,0,0,0,-2,-2,-5,0,0,0,0,-1], bottom=[-3,0,1,0,3,-2,5,0,0,0,0,0], bar=(2,0), borne=(0,0), inf=False),
   2400: dict(top=[1,0,-2,-2,-3,-2,-2,-2,2,0,-1,2], bottom=[0,0,0,0,2,2,3,0,0,2,-1,1], bar=(0,0), borne=(0,0), inf=False),
   3600: dict(top=[2,0,1,-1,-2,-1,-3,0,1,1,0,-2], bottom=[-4,-1,0,0,-1,3,5,0,0,0,0,0], bar=(2,0), borne=(0,0), inf=False),
   4200: dict(top=[0,0,0,0,0,-2,-3,2,0,2,-4,-4], bottom=[0,-2,1,0,0,2,2,2,0,0,3,1], bar=(0,0), borne=(0,0), inf=False),
  },
  quarantined={300:"title card, no board",3000:"hand occluding bottom right stacks"}),
}

def frame_path(sid,t): return os.path.join(DATA,sid,"frame_%05ds.jpg"%t)
def corners_for(src,t): return src.get("corner_overrides",{}).get(t,src["corners"])
def col_frac(i):
    c=38+22*i if i<6 else 188+22*(i-6)
    return (c-24)/288.0
def quad_point(q,u,v):
    # bilinear, q TL TR BR BL
    top=(q[0][0]+(q[1][0]-q[0][0])*u, q[0][1]+(q[1][1]-q[0][1])*u)
    bot=(q[3][0]+(q[2][0]-q[3][0])*u, q[3][1]+(q[2][1]-q[3][1])*u)
    return (top[0]+(bot[0]-top[0])*v, top[1]+(bot[1]-top[1])*v)

def sign_evidence(sid,src):
    pos_y,neg_y,pos_rgb,neg_rgb=[],[],[],[]
    per_frame={}
    r=10 if src["size"][0]>=1920 else 7
    for t,lab in sorted(src["labeled"].items()):
        q=corners_for(src,t)
        im=np.asarray(Image.open(frame_path(sid,t)).convert("RGB")).astype(float)
        fp,fn=[],[]
        for side,vals in (("top",lab["top"]),("bottom",lab["bottom"])):
            for i,v in enumerate(vals):
                if v==0: continue
                cx,cy=quad_point(q,col_frac(i),0.043 if side=="top" else 0.957)
                disk=im[int(cy)-r:int(cy)+r+1,int(cx)-r:int(cx)+r+1]
                yy,xx=np.mgrid[-r:r+1,-r:r+1]
                disk=disk[(xx*xx+yy*yy)<=r*r]
                med=np.median(disk,axis=0)
                y709=float(0.2126*med[0]+0.7152*med[1]+0.0722*med[2])
                if v>0: pos_y.append(y709);pos_rgb.append(med.tolist());fp.append(round(y709,1))
                else: neg_y.append(y709);neg_rgb.append(med.tolist());fn.append(round(y709,1))
        per_frame[str(t)]={"positive_y709":fp,"negative_y709":fn}
    def stats(ys,rgbs):
        return {"n_checkers_sampled":len(ys),"median_y709":round(statistics.median(ys),2),
                "mean_y709":round(statistics.mean(ys),2),"min_y709":round(min(ys),2),
                "max_y709":round(max(ys),2),
                "median_rgb":[round(float(np.median([c[k] for c in rgbs])),1) for k in range(3)]}
    ev={"source_id":sid,"positive_color":src["pos"],"negative_color":src["neg"],
        "method":"median RGB of center disk (radius %dpx) on first checker of every occupied point in every labeled frame, bilinear quad position, Rec709 Y"%r,
        "positive":stats(pos_y,pos_rgb),"negative":stats(neg_y,neg_rgb),"per_frame":per_frame}
    ev["median_gap_y709"]=round(ev["positive"]["median_y709"]-ev["negative"]["median_y709"],2)
    ev["positive_is_lighter"]=ev["median_gap_y709"]>0
    assert ev["positive_is_lighter"],(sid,ev)
    return ev

def main():
    canon=set()
    with open(CANON_MANIFEST) as f:
        for line in f:
            if line.strip(): canon.add(json.loads(line)["source_id"])
    for sid in SOURCES: assert sid not in canon,sid
    evidence={};label_rows=[];manifest_rows=[]
    for sid,src in SOURCES.items():
        ev=sign_evidence(sid,src);evidence[sid]=ev
        manifest_rows.append({"source_id":sid,"kind":"source",
            "url":"https://www.youtube.com/watch?v="+sid,"title":src["title"],
            "channel":src["channel"],"license":"unknown, local eval only",
            "board_type":"broadcast",
            "usability_notes":("new pristine source iter12, overhead physical board, "+src["appearance"]
                +", %s is the higher luminance set by per-checker center sample "
                  "(median Y709 %.1f, n=%d, vs %s %.1f, n=%d), labels from physical "
                  "board only, insets clocks score and analysis not used, held out, "
                  "training workers must not use this source"
                %(src["pos"],ev["positive"]["median_y709"],ev["positive"]["n_checkers_sampled"],
                  src["neg"],ev["negative"]["median_y709"],ev["negative"]["n_checkers_sampled"])),
            "local_path":os.path.join(DATA,sid),"duration_s":src["duration_s"]})
        for t,lab in sorted(src["labeled"].items()):
            path=frame_path(sid,t);assert os.path.exists(path),path
            points=list(reversed(lab["bottom"]))+list(lab["top"])
            pos_total=sum(v for v in points if v>0)+lab["bar"][0]+lab["borne"][0]
            neg_total=sum(-v for v in points if v<0)+lab["bar"][1]+lab["borne"][1]
            assert (pos_total,neg_total)==(15,15),(sid,t,pos_total,neg_total)
            label_rows.append({"status":"labeled","source_id":sid,"frame_path":path,
                "timestamp_in_video_s":t,"positive_color":src["pos"],"negative_color":src["neg"],
                "points":points,"bar":{"positive":lab["bar"][0],"negative":lab["bar"][1]},
                "borne_off":{"positive":lab["borne"][0],"negative":lab["borne"][1]},
                "borne_off_inferred":lab["inf"],"totals_check":{"positive":15,"negative":15},
                "board_corners_px":corners_for(src,t),"tray_side":"both",
                "image_size_px":src["size"],"iteration":12,"board_orientation":src["orient"],
                "notes":"iter12 pristine held out, manual inner field corners from tick grid overlay, positive is higher luminance set, sign evidence in sign-evidence-iter12.json, training workers must not use",
                "positive_is_lighter":True})
            manifest_rows.append({"source_id":sid,"kind":"frame",
                "url":"https://www.youtube.com/watch?v=%s&t=%ds"%(sid,t),
                "timestamp_in_video_s":t,"license":"unknown, local eval only",
                "board_type":"broadcast","usability_notes":"labeled","local_path":path})
        for t,reason in sorted(src["quarantined"].items()):
            path=frame_path(sid,t);assert os.path.exists(path),path
            label_rows.append({"status":"quarantined","source_id":sid,"frame_path":path,
                "timestamp_in_video_s":t,"iteration":12,"reason":reason,
                "board_orientation":src["orient"]})
            manifest_rows.append({"source_id":sid,"kind":"frame",
                "url":"https://www.youtube.com/watch?v=%s&t=%ds"%(sid,t),
                "timestamp_in_video_s":t,"license":"unknown, local eval only",
                "board_type":"broadcast","usability_notes":"quarantined","local_path":path})
    with open(os.path.join(HERE,"labels-additions-iter12.jsonl"),"w") as f:
        for r in label_rows: f.write(json.dumps(r)+"\n")
    with open(os.path.join(HERE,"manifest-additions-iter12.jsonl"),"w") as f:
        for r in manifest_rows: f.write(json.dumps(r)+"\n")
    with open(os.path.join(HERE,"sign-evidence-iter12.json"),"w") as f:
        json.dump({"iteration":12,"convention":"positive_is_lighter, positive is the higher luminance checker set","sources":evidence},f,indent=2)
    lab=sum(1 for r in label_rows if r["status"]=="labeled")
    quar=sum(1 for r in label_rows if r["status"]=="quarantined")
    print("labeled",lab,"quarantined",quar,"sources",len(SOURCES))
    for sid,ev in evidence.items():
        print(sid,ev["positive_color"],ev["positive"]["median_y709"],"vs",ev["negative_color"],ev["negative"]["median_y709"],"gap",ev["median_gap_y709"])

if __name__=="__main__": main()
