#!/usr/bin/env python3
"""Iteration 14 pristine sources: freeze labels, corners, sign evidence.

Labels read stack by stack from the physical board only, using tick grid
crops in overlays/ (rotated crops for the portrait German board).
Digital insets, clocks, score, pip counts and move lists were not used.
Positive is the higher luminance checker set in every labeled source,
verified by per-checker center disk samples (Rec709 Y) on the first
checker of every occupied point in every labeled frame, with bilinear
quad interpolation. Uncertain frames are quarantined, never guessed.
Canonical files are not edited. Proposed additions are separate files
for coordinator merge. Downloaded frames stay local under
iter14-data/frames-local and must never be committed or redistributed.
No em dashes.
"""
import json, os, statistics
import numpy as np
from PIL import Image
from corners import CORNERS

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "frames-local")
CANON_MANIFEST = os.path.expanduser(
    "~/workspace/goals/backgammon-mastermind-board-scanner/hidden_files/data-manifest.jsonl")

def orient(tilt, notes, rotation=0):
    return {"home_board_side": "unknown", "camera_tilt_deg_est": tilt,
            "camera_tilt_source": "visual_estimate", "image_aspect": "landscape",
            "board_rotation_deg_est": rotation, "near_edge": "unknown", "tray_side": "both",
            "orientation_confidence": "medium", "notes": notes}

def L(top,bottom,bar=(0,0),borne=(0,0),inf=False):
    return dict(top=top,bottom=bottom,bar=bar,borne=borne,inf=inf)

SOURCES = {
 "TMP3jo_Fu0I": dict(
  title="Nordic open 2023 day 4 Finals",
  channel="Backgammon News", duration_s=14415, board_type="broadcast",
  pos="white", neg="black", size=[1280,720],
  appearance="dark charcoal field, gold and white points, gold case and trays, white vs black checkers, overhead broadcast with room inset at left not used",
  orient=orient(5,"overhead broadcast, fixed camera"),
  labeled={
   2700: L([-2,0,0,0,2,4,0,3,0,0,1,-5],[2,-2,0,0,-2,-3,-1,0,0,0,0,3]),
   6300: L([0,-2,0,2,4,3,3,3,0,0,0,-1],[0,-3,-2,-1,-3,0,-1,-1,-1,0,0,0]),
   7200: L([0,-3,2,2,4,0,2,2,0,1,0,0],[-2,-2,-2,-3,-3,0,0,1,0,0,0,1]),
   8100: L([0,1,1,2,2,0,0,1,0,0,0,0],[-1,2,-3,2,-3,0,0,-3,0,-3,-2,3],bar=(1,0)),
   9000: L([2,2,0,1,3,0,2,2,0,-2,0,-2],[1,0,-2,-3,-2,0,-2,0,-1,0,-1,2]),
  },
  quarantined={3600:"hand occluding bottom home stacks, mid move",
   4500:"white totals reach 14 with no borne off checker visible in trays, not guessed",
   5400:"arm occluding top right stacks, mid move",
   9900:"hand occluding top left stacks",
   10800:"hand occluding top left stacks, mid move",
   11700:"hand occluding bottom left stacks",
   12600:"arm occluding right half stacks, mid move"}),
 "8ZhSr8R2WO0": dict(
  title="12th UK Open Final day",
  channel="The UK Backgammon Federation", duration_s=26350, board_type="broadcast",
  pos="white", neg="blue", size=[1920,1080],
  appearance="teal field, dark and mid blue points, white vs blue marbled checkers, later frames a more saturated blue set on the same board, player insets at left not used",
  orient=orient(5,"overhead broadcast, fixed camera, player insets ignored"),
  labeled={
   3600: L([0,-2,-2,0,0,-4,0,-3,0,0,0,3],[0,0,2,2,2,3,-2,2,0,0,1,-2]),
   5400: L([-2,0,-2,-3,-3,-3,0,0,0,-1,-1,0],[2,0,3,2,0,4,2,0,1,0,0,1]),
   7200: L([1,-2,1,0,0,-4,0,-3,0,-1,0,3],[0,0,0,2,0,3,-2,4,0,0,0,-3],bar=(1,0)),
   21600: L([0,0,1,1,-3,-4,-3,-3,0,0,0,1],[2,-1,1,0,2,3,0,2,0,1,1,0],bar=(0,1)),
   23400: L([0,-3,-3,0,2,-3,-2,-2,0,0,0,0],[3,2,2,2,1,2,0,0,0,1,0,0],bar=(0,2)),
  },
  quarantined={9000:"break screen, no board visible",
   10800:"hand occluding bottom left stacks",
   12600:"break screen, no board visible",
   14400:"hand over bottom point 9 stack, count not forced",
   16200:"between games setup, checkers in trays, not a game position",
   18000:"break screen, no board visible",
   19800:"hand occluding top left stacks, mid move"}),
 "gxC5xkbN6vA": dict(
  title="UBC 2026 Contender FINAL - Stockholm - Match 1",
  channel="Backgammon Galaxy", duration_s=3597, board_type="broadcast",
  pos="white", neg="black", size=[1920,1080],
  appearance="sage green field, coral and cream points, white vs black checkers, analysis panel at right not used",
  orient=orient(5,"overhead broadcast, fixed camera, analysis panel at right ignored"),
  labeled={
   900: L([-2,0,0,1,3,0,2,2,2,0,-3,1],[0,0,2,-1,-3,0,-3,-3,2,0,0,0]),
   1200: L([0,0,0,1,2,-1,2,2,2,2,-2,1],[0,0,2,-2,-2,-1,-2,-2,-2,0,1,-1]),
   1500: L([0,1,0,1,0,2,2,2,2,2,-3,-1],[1,0,0,0,-2,0,-4,-2,-2,0,1,1],bar=(0,1)),
   1800: L([0,0,0,2,-1,0,2,2,3,4,-4,2],[0,0,0,0,-2,0,-3,-3,-2,0,0,0]),
   2100: L([-1,0,0,0,-1,0,0,0,0,3,-1,2],[0,0,0,0,-2,-1,-2,-3,-2,-2,0,0],borne=(10,0),inf=True),
   2700: L([1,0,0,2,3,0,5,2,0,0,0,0],[0,0,0,0,0,0,-5,2,-2,-3,0,-3],borne=(0,2),inf=True),
   3000: L([-3,0,0,0,3,1,4,0,0,2,0,-2],[3,-1,0,0,-3,0,-4,0,0,0,-2,2]),
  },
  quarantined={300:"arm occluding top right stacks, mid move",
   600:"arm occluding right half stacks, mid move",
   2400:"hand and blur occluding top left stacks",
   3300:"hand holding a checker at top left, mid move"}),
 "wMPtrQd4XHw": dict(
  title="Great Vancouver Tournament Wednesday November 11, 2026 Camera #1 Hossein M. vs  Mehran",
  channel="Canada Backgammon Association - CBGA", duration_s=2115, board_type="club handheld",
  pos="white", neg="black", size=[1920,1080],
  appearance="light wood field, dark brown and cream points, white vs black checkers, wide fisheye club overhead with barrel distortion and frequent hands and blur",
  orient=orient(10,"fisheye club overhead, barrel distortion, manual corners are a quad approximation"),
  labeled={
   525: L([2,0,0,0,0,-5,0,-3,0,0,0,5],[-2,0,0,0,0,5,0,3,0,0,0,-5]),
   1200: L([0,0,0,0,2,-5,0,-4,0,0,0,2],[0,0,0,0,-1,5,0,3,2,1,0,-5]),
  },
  quarantined={75:"white checker mid board at point 17 and black totals reach 14, ambiguous, not guessed",
   150:"hands and motion blur occluding stacks",
   225:"arm occluding center stacks",
   300:"arm occluding right half stacks, mid move",
   375:"hands occluding bottom stacks",
   450:"hand occluding bottom center stacks",
   600:"blurred overlapping stacks at points 7 and 1, counts not forced",
   675:"motion blur, stack counts ambiguous",
   750:"white bottom stack counts ambiguous under blur",
   825:"arm occluding right half stacks",
   900:"ambiguous dark blob at top point 16, totals do not force a unique reading",
   975:"hands occluding bottom stacks",
   1050:"hand and cup occluding bottom right stacks",
   1125:"between games setup, most checkers off the board",
   1275:"arm occluding top right stacks",
   1350:"arm and blur occluding right half",
   1425:"between games setup, checkers in trays",
   1500:"between games setup, checkers in trays",
   1575:"between games setup, checkers in trays",
   1650:"between games setup, checkers in trays",
   1725:"between games setup, checkers in trays",
   1800:"between games setup, checkers in trays",
   1875:"between games setup, checkers in trays",
   2025:"between games setup, checkers in trays"}),
 "qpiwSFMLCV4": dict(
  title="Mochy vs Alexandra Knupfer 9p (German Championship 2017) 1/2",
  channel="Mochy Backgammon", duration_s=2891, board_type="broadcast",
  pos="white", neg="black", size=[1920,1080],
  appearance="tan field, black and brown points, white vs black checkers, board long axis vertical in image, canonical corners are a 90 degree rotation of image order",
  orient=orient(5,"overhead broadcast, board long axis vertical in image, canonical corners in TL TR BR BL order with original image coordinates, labels read from rotated tick crops",rotation=90),
  labeled={
   1000: L([2,0,0,1,-3,0,-3,0,0,0,-2,0],[-4,0,2,2,2,-2,4,0,2,0,0,-1]),
   1400: L([3,0,0,0,-3,0,-5,-2,0,0,0,0],[-5,0,2,0,2,0,3,2,0,2,1,0]),
   1600: L([3,2,0,0,-1,0,-3,0,1,-2,0,-2],[-4,0,-1,0,3,0,5,0,-1,1,0,-1]),
   2200: L([-1,0,0,-2,0,0,-3,-3,0,-2,0,-3],[0,2,0,0,2,0,2,2,3,2,2,-1]),
   2600: L([3,0,0,0,-1,-2,-5,-3,2,0,1,1],[-2,0,-2,0,0,0,3,0,2,0,2,0],bar=(1,0)),
  },
  quarantined={200:"hand occluding bottom stacks, mid move",
   400:"hand at top and white totals reach 14, missing checker not forced",
   600:"hand occluding bottom right stacks, mid move",
   800:"hand occluding bottom right stacks, mid move",
   1200:"hand holding a checker at point 1, mid move",
   1800:"head occluding bottom right stacks",
   2000:"arm occluding bottom stacks",
   2400:"hand occluding top center stacks, bearoff end"}),
 "1-hji8Z7stI": dict(
  title="Backgammon World Championship Final 2023 (54th Edition)",
  channel="Backgammon Galaxy", duration_s=17408, board_type="broadcast",
  pos="light blue", neg="pink", size=[1920,1080],
  appearance="purple field, pink and light blue points, light blue vs pink marbled checkers, digital inset and analysis at right not used",
  orient=orient(5,"overhead broadcast, fixed camera, digital inset and analysis ignored"),
  labeled={
   1800: L([-3,0,0,0,2,2,3,3,0,0,-1,-1],[3,0,0,0,-1,-2,-3,-2,-2,2,0,0]),
   3600: L([-3,0,0,0,4,0,2,0,1,2,0,2],[4,0,0,-2,-2,0,-3,-2,-2,0,0,0],bar=(0,1)),
   5400: L([-4,0,0,0,3,0,4,-2,0,2,1,0],[3,0,0,0,-2,0,-3,2,0,-2,0,-2]),
   7200: L([-2,1,0,0,2,-1,2,3,-2,2,0,0],[2,0,0,0,0,2,-3,-2,-3,-2,0,0],bar=(1,0)),
   9000: L([-2,0,1,0,0,0,2,2,2,1,2,-1],[3,0,0,0,-5,0,-4,-2,0,0,0,2],bar=(0,1)),
   10800: L([-2,0,0,0,2,0,4,2,-3,0,-1,0],[4,0,0,0,-3,0,-4,3,-2,0,0,0]),
  },
  quarantined={12600:"commentary shot, no board visible",
   14400:"hand occluding bottom home stacks",
   16200:"venue shot, no board visible"}),
 "d22p-zq6evs": dict(
  title="7. Antalya Tavla Şampiyonası Ana Aktivite İlk Final",
  channel="Elite Backgammon Events", duration_s=4616, board_type="room view tilted",
  pos="red", neg="black", size=[638,360],
  appearance="cream field, red and black points, red vs black checkers, tilted room camera, board long axis vertical in image, low resolution",
  orient=orient(30,"tilted room camera, board long axis vertical in image, canonical corners in TL TR BR BL order with original image coordinates",rotation=90),
  labeled={},
  quarantined={1500:"low resolution tilted room view, hand occluding center, stack counts ambiguous, not guessed",
   2400:"low resolution tilted room view, stack counts ambiguous, not guessed",
   3300:"low resolution tilted room view, stack counts ambiguous, not guessed",
   4200:"low resolution tilted room view, arm occluding center, stack counts ambiguous, not guessed"}),
}

def frame_path(sid,t): return os.path.join(DATA,sid,"frame_%05ds.jpg"%t)
def col_frac(i):
    c=38+22*i if i<6 else 188+22*(i-6)
    return (c-24)/288.0
def quad_point(q,u,v):
    top=(q[0][0]+(q[1][0]-q[0][0])*u, q[0][1]+(q[1][1]-q[0][1])*u)
    bot=(q[3][0]+(q[2][0]-q[3][0])*u, q[3][1]+(q[2][1]-q[3][1])*u)
    return (top[0]+(bot[0]-top[0])*v, top[1]+(bot[1]-top[1])*v)

def sign_evidence(sid,src):
    pos_y,neg_y,pos_rgb,neg_rgb=[],[],[],[]
    per_frame={}
    r=10 if src["size"][0]>=1920 else 7
    for t,lab in sorted(src["labeled"].items()):
        q=CORNERS[sid]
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
    # every frame file on disk accounted for exactly once
    for sid,src in SOURCES.items():
        on_disk={int(fn[6:11]) for fn in os.listdir(os.path.join(DATA,sid))}
        accounted=set(src["labeled"])|set(src["quarantined"])
        assert on_disk==accounted,(sid,sorted(on_disk-accounted),sorted(accounted-on_disk))
    evidence={};label_rows=[];manifest_rows=[]
    for sid,src in SOURCES.items():
        if src["labeled"]:
            ev=sign_evidence(sid,src);evidence[sid]=ev
            sign_note=(", %s is the higher luminance set by per-checker center sample "
                  "(median Y709 %.1f, n=%d, vs %s %.1f, n=%d)"
                %(src["pos"],ev["positive"]["median_y709"],ev["positive"]["n_checkers_sampled"],
                  src["neg"],ev["negative"]["median_y709"],ev["negative"]["n_checkers_sampled"]))
        else:
            sign_note=", no labeled frames, all probed frames quarantined, no sign evidence"
        manifest_rows.append({"source_id":sid,"kind":"source",
            "url":"https://www.youtube.com/watch?v="+sid,"title":src["title"],
            "channel":src["channel"],"license":"unknown, local eval only",
            "board_type":src["board_type"],
            "usability_notes":("new pristine source iter14, physical board, "+src["appearance"]
                +sign_note+", labels from physical board only, insets clocks score "
                  "and analysis not used, held out, training workers must not use this source"),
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
                "board_corners_px":CORNERS[sid],"tray_side":"both",
                "image_size_px":src["size"],"iteration":14,"board_orientation":src["orient"],
                "notes":"iter14 pristine held out, manual inner field corners from tick grid overlay, positive is higher luminance set, sign evidence in sign-evidence-iter14.json, training workers must not use",
                "positive_is_lighter":True})
            manifest_rows.append({"source_id":sid,"kind":"frame",
                "url":"https://www.youtube.com/watch?v=%s&t=%ds"%(sid,t),
                "timestamp_in_video_s":t,"license":"unknown, local eval only",
                "board_type":src["board_type"],"usability_notes":"labeled","local_path":path})
        for t,reason in sorted(src["quarantined"].items()):
            path=frame_path(sid,t);assert os.path.exists(path),path
            label_rows.append({"status":"quarantined","source_id":sid,"frame_path":path,
                "timestamp_in_video_s":t,"iteration":14,"reason":reason,
                "board_orientation":src["orient"]})
            manifest_rows.append({"source_id":sid,"kind":"frame",
                "url":"https://www.youtube.com/watch?v=%s&t=%ds"%(sid,t),
                "timestamp_in_video_s":t,"license":"unknown, local eval only",
                "board_type":src["board_type"],"usability_notes":"quarantined","local_path":path})
    with open(os.path.join(HERE,"labels-additions-iter14.jsonl"),"w") as f:
        for r in label_rows: f.write(json.dumps(r,ensure_ascii=False)+"\n")
    with open(os.path.join(HERE,"manifest-additions-iter14.jsonl"),"w") as f:
        for r in manifest_rows: f.write(json.dumps(r,ensure_ascii=False)+"\n")
    with open(os.path.join(HERE,"sign-evidence-iter14.json"),"w") as f:
        json.dump({"iteration":14,"convention":"positive_is_lighter, positive is the higher luminance checker set","sources":evidence},f,indent=2,ensure_ascii=False)
    lab=sum(1 for r in label_rows if r["status"]=="labeled")
    quar=sum(1 for r in label_rows if r["status"]=="quarantined")
    print("labeled",lab,"quarantined",quar,"sources",len(SOURCES))
    for sid,ev in evidence.items():
        print(sid,ev["positive_color"],ev["positive"]["median_y709"],"vs",ev["negative_color"],ev["negative"]["median_y709"],"gap",ev["median_gap_y709"],
              "pos_range",ev["positive"]["min_y709"],ev["positive"]["max_y709"],
              "neg_range",ev["negative"]["min_y709"],ev["negative"]["max_y709"])
    import hashlib
    for fn in ["labels-additions-iter14.jsonl","manifest-additions-iter14.jsonl","sign-evidence-iter14.json"]:
        print(fn,hashlib.md5(open(os.path.join(HERE,fn),"rb").read()).hexdigest())

if __name__=="__main__": main()
