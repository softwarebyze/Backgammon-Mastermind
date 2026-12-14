#!/usr/bin/env python3
"""Iteration 13 pristine sources: freeze labels, corners, sign evidence.

Labels read stack by stack from the physical board only, using tick grid
crops in overlays/. Digital insets, clocks, score, pip counts and move
lists were not used. Positive is the higher luminance checker set in
every labeled source, verified by per-checker center disk samples
(Rec709 Y) on the first checker of every occupied point in every
labeled frame, with bilinear quad interpolation so the tilted Newcastle
board is sampled on its manual quad. Uncertain frames are quarantined,
never guessed. Canonical files are not edited. Proposed additions are
separate files for coordinator merge. Downloaded frames stay local
under iter13-data/frames-local and must never be committed or
redistributed. No em dashes.
"""
import json, os, statistics
import numpy as np
from PIL import Image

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
 "INBl6hpapu0": dict(
  title="Burak ÇULHACI - İzzettin GÜLŞEN | TTB 2024 Süper Final",
  channel="Tavla TV", duration_s=2500, board_type="broadcast",
  pos="blue", neg="black", size=[1920,1080],
  corners=[[477,113],[1463,113],[1463,983],[477,983]],
  appearance="tan field, red and black points, printed red circular logos, blue vs black checkers, strong sunlight and shadow diagonal across board",
  orient=orient(5,"overhead broadcast, fixed camera, sunlight shadow diagonal"),
  labeled={
   500: L([4,0,0,0,-4,2,-3,0,-2,0,0,0],[-5,0,-1,0,1,0,2,2,0,2,0,2]),
   900: L([5,0,0,0,-3,0,-5,0,0,0,0,2],[-5,0,0,0,3,0,5,0,0,0,0,-2]),
   1000: L([3,-2,-1,0,-2,-1,-2,-2,-2,0,2,1],[-2,0,0,0,4,0,4,0,0,0,0,-1],bar=(1,0)),
   1200: L([3,0,0,0,0,1,-2,-2,-2,-3,3,-3],[0,-2,0,0,4,-1,4,0,0,0,0,0]),
   1700: L([-2,0,-1,0,-1,0,-1,-2,-2,-2,-2,-1],[0,-1,1,1,2,0,3,4,1,1,1,1]),
   1800: L([0,0,0,0,-1,0,-3,-2,-3,-2,-2,-2],[0,0,0,0,0,0,6,6,1,1,0,1]),
   2000: L([2,0,0,0,0,-2,-2,-2,-2,-2,1,0],[-3,0,-1,2,0,2,3,2,0,2,0,1],borne=(0,1),inf=True),
   2300: L([0,0,0,0,0,-2,-3,-2,-3,-2,1,-1],[0,0,0,0,0,0,0,4,2,4,4,-2]),
   2400: L([0,0,0,0,0,0,-3,-3,-3,-3,0,-2],[0,0,-1,0,0,0,0,0,0,2,6,6],bar=(1,0)),
  },
  quarantined={400:"arm occluding left half stacks, mid move",600:"hand occluding bottom left stacks",
   1400:"arm occluding bottom center stacks",1500:"arm occluding left half stacks, mid move",
   2100:"hand and cup occluding bottom left stacks"}),
 "JaPAxKShNsg": dict(
  title="Newcastle NEBA Backgammon club night - 3 point round robin matches vs Lewis Fairfax",
  channel="Kingstar1875", duration_s=2771, board_type="club handheld",
  pos="white", neg="black", size=[872,720],
  corners=[[175,70],[700,125],[685,590],[165,635]],
  appearance="green field, orange and white points, white vs black marbled checkers, black case and trays, genuinely angled club camera, board diagonal in frame, manual quad corners",
  orient=orient(20,"angled club overhead, board diagonal in frame, manual quad corners, position reconciles to 15 and 15 on every labeled frame",rotation=6),
  labeled={
   450: L([2,0,0,0,-2,0,-2,1,-3,-3,-1,-2],[0,-2,0,0,1,2,2,3,2,2,0,0]),
   750: L([3,-1,0,0,-3,-2,-5,0,0,0,0,2],[-2,1,1,0,3,0,5,0,0,0,-1,-1]),
   1050: L([0,1,0,2,-2,-2,-5,0,0,0,-2,1],[0,0,0,0,2,0,4,-2,2,-2,2,1]),
   1650: L([2,0,0,0,-1,0,-3,-2,0,-2,0,2],[-5,0,1,0,4,0,4,0,2,-2,0,0]),
   1800: L([3,0,0,0,-4,1,-2,-3,0,-3,0,0],[0,0,0,0,4,0,3,2,2,-3,0,0]),
   2400: L([0,0,0,0,-1,0,-3,0,-2,-2,-3,-1],[0,2,0,0,0,-2,4,3,4,-1,0,2]),
  },
  quarantined={300:"hand occluding top stacks, mid move",600:"arm occluding right half stacks",
   900:"ambiguous overlapping white count at point 13, totals do not force a unique reading",
   1200:"arm occluding right half stacks, mid move",1350:"hand occluding bottom right stacks, mid move",
   1500:"arm occluding left half stacks",1950:"arm occluding center and bar",
   2100:"finger and arm occluding center and bottom left stacks",
   2250:"hand occluding bottom right stacks",2550:"hand occluding top right stacks, mid move"}),
 "NSeAeVS31kQ": dict(
  title="LIVE - Mochy vs Alexandra Knupfer - 3rd Greek Grand Prix",
  channel="Mochy Backgammon", duration_s=7487, board_type="broadcast",
  pos="cream", neg="purple", size=[1920,1080],
  corners=[[431,119],[1339,119],[1339,951],[431,951]],
  appearance="cream field, mauve pink and gold tan points, cream vs dark purple brown checkers, digital analysis panel at right not used",
  orient=orient(5,"overhead broadcast, fixed camera, analysis panel at right ignored"),
  labeled={
   2100: L([-2,0,0,0,0,0,2,2,3,3,2,2],[0,-2,0,0,-3,0,-4,0,-2,0,0,0],bar=(0,2),borne=(1,0)),
   2700: L([-5,0,0,0,3,0,5,0,0,0,0,-2],[5,0,0,0,-3,0,-5,0,0,0,0,2]),
   3000: L([-2,0,0,0,2,2,4,0,-2,1,0,0],[4,0,-2,0,-2,-2,-5,1,0,0,0,1]),
   3600: L([0,0,1,0,1,0,2,2,1,2,2,0],[1,0,-3,0,0,-4,-3,2,-3,-2,0,1]),
   3900: L([2,0,0,0,0,0,1,2,2,2,3,2],[0,0,-2,0,0,-4,-3,0,-2,-2,1,-2]),
   5400: L([0,2,0,0,0,0,3,3,3,3,0,-2],[0,0,0,0,-4,-2,-4,-3,0,0,1,0]),
   6300: L([-3,0,0,0,3,0,2,2,0,2,-2,0],[4,0,-1,0,-4,0,-5,0,0,0,1,1]),
   6600: L([-1,1,0,2,0,3,4,-2,2,0,0,-1],[0,0,0,-1,-2,-2,-4,-2,2,0,0,0],bar=(1,0)),
  },
  quarantined={900:"hand blur occluding right half stacks",1200:"hand occluding bottom right stacks",
   1800:"hand occluding bottom right stacks",4500:"hand occluding top center stacks, mid move",
   4800:"arm occluding top left stacks",7200:"hand occluding top left stacks"}),
 "xfa81hCeKRM": dict(
  title="SÜPER FİNAL 2019. CİHANGİR ÇETİNEL & OĞUZ USER",
  channel="FM Backgammon Organization", duration_s=2147, board_type="broadcast",
  pos="white", neg="blue", size=[1280,720],
  corners=[[253,50],[1012,50],[1012,630],[253,630]],
  appearance="dark wood brown field, white and black points, white vs blue checkers, printed fm gammon logo",
  orient=orient(5,"overhead broadcast, fixed camera"),
  labeled={
   1000: L([4,0,0,-1,0,-2,-3,-2,-2,-2,0,0],[0,0,0,0,1,2,3,2,3,-2,0,-1]),
   1050: L([2,0,0,0,0,0,-2,-2,-2,-2,-1,-3],[0,0,0,0,0,2,5,2,3,-2,0,-1],borne=(1,0),inf=True),
   1100: L([0,0,0,-1,1,0,-2,-2,-2,-2,0,-3],[0,0,0,0,0,3,0,4,2,4,-1,0],borne=(1,2),inf=True),
   1150: L([0,0,0,0,0,0,-1,-3,-2,-2,0,-4],[0,0,0,0,0,2,5,2,3,-2,2,-1],borne=(1,0),inf=True),
   1200: L([-1,0,0,0,0,0,-3,-2,-2,-2,0,-4],[0,0,0,0,0,0,4,4,3,-1,3,0],borne=(1,0)),
   1850: L([0,0,0,0,-2,-2,-3,-2,-2,-2,-1,0],[-1,0,0,0,0,0,0,4,0,3,3,3],bar=(1,0),borne=(1,0),inf=True),
   1900: L([0,0,0,0,-1,-2,0,-2,-2,-3,-2,-3],[0,0,0,0,0,0,0,2,2,2,2,6],bar=(1,0)),
   1950: L([0,0,0,0,0,0,0,-3,-3,-2,-3,-3],[0,0,1,0,-1,0,0,2,2,2,2,6]),
   2050: L([0,0,0,0,0,0,0,-3,-2,-3,-3,-1],[0,0,0,0,0,0,0,2,0,0,1,5],borne=(7,3),inf=True),
  },
  quarantined={1300:"arms occluding center and bottom right stacks",1450:"hand occluding bottom center stacks",
   1500:"hand occluding top left stacks",1600:"hand occluding top left stacks",
   1750:"white totals do not reconcile uniquely, possible miscount in home stacks, not guessed",
   1800:"hand occluding top left stacks"}),
 "IE3kj5dPiOw": dict(
  title="NY Metropolitan Backgammon Championship - Mochy vs Mario Kühl",
  channel="Mochy Backgammon", duration_s=3220, board_type="broadcast",
  pos="red", neg="black", size=[1920,1080],
  corners=[[702,110],[1623,110],[1623,931],[702,931]],
  appearance="grey field, red and black points, red vs black marbled checkers, strong glare whitening some far home checkers, red on grey theme",
  orient=orient(5,"overhead broadcast, fixed camera, glare at far home corner"),
  labeled={},
  quarantined={900:"position reconciles but red vs black median luminance gap is negative and glare whitened far home checkers make sign ambiguous, not labeled",
   3000:"position reconciles but red vs black median luminance gap is negative and glare whitened far home checker makes sign ambiguous, not labeled",
   300:"glare whitened far home checkers, side totals do not reconcile uniquely",
   600:"glare whitened far home checkers, side totals do not reconcile uniquely",
   1200:"hand occluding top right stacks, mid move",
   1500:"glare whitened far home checkers, side totals do not reconcile uniquely",
   1800:"hand at top right and glare whitened far home stack, side totals ambiguous",
   2100:"glare whitened far home checkers, side totals do not reconcile uniquely",
   2400:"hand occluding top left stacks, mid move",
   2700:"arm occluding center and bottom right stacks, mid move"}),
 "k2zW4A00C2c": dict(
  title="D4, S2 EVENING - 2026 Wisconsin Backgammon Championship",
  channel="U.S. Backgammon Federation - USBGF", duration_s=14708, board_type="broadcast",
  pos="cream", neg="pink", size=[1920,1080],
  corners=[[184,65],[1126,65],[1126,995],[184,995]],
  appearance="purple field, white and black points, printed Backgammon.com logos, cream vs pink checkers",
  orient=orient(5,"overhead broadcast, fixed camera"),
  labeled={
   1800: L([4,0,-1,0,-3,0,-3,-2,0,0,1,2],[-4,0,0,0,2,1,5,0,0,0,0,-2]),
   3600: L([0,0,-1,0,0,0,-4,-3,-2,-2,-2,-1],[0,0,0,0,0,0,3,0,0,1,4,1],borne=(6,0),inf=True),
   5400: L([4,0,0,0,-3,1,-5,0,0,0,0,1],[-5,1,0,0,3,0,5,0,0,0,0,-2]),
   7200: L([4,0,0,0,-3,1,-4,0,0,0,0,-1],[-5,0,1,0,3,0,5,0,0,-1,0,-1],bar=(1,0)),
   10800: L([0,0,0,0,2,-3,-3,-2,-2,1,0,0],[-2,0,0,0,0,3,3,2,2,-2,0,2],bar=(0,1)),
   12600: L([2,-3,0,0,0,-2,-3,-2,2,0,0,1],[-4,0,1,0,2,0,2,2,-1,2,0,1]),
  },
  quarantined={9000:"break sign occluding left half board"}),
 "NwB5IsCA8Cw": dict(
  title="INTERNATIONAL BACKGAMMON TOURNAMENT SOCHI CUP 3 DAY CAM 2 part 2",
  channel="Профессиональная Спортивная Лига Нард", duration_s=7720, board_type="room view tilted",
  pos="red", neg="green", size=[854,480],
  corners=[[195,375],[215,105],[470,105],[490,375]],
  appearance="black field, light and dark points, red vs green checkers, tilted room camera, board long axis vertical in image, low resolution",
  orient=orient(35,"tilted room camera, board long axis vertical in image, canonical corners in TL TR BR BL order with original image coordinates",rotation=90),
  labeled={},
  quarantined={900:"low resolution tilted room view, stack counts ambiguous, not guessed",
   1800:"low resolution tilted room view, stack counts ambiguous, not guessed",
   2700:"hand near board and low resolution tilted room view, stack counts ambiguous",
   3600:"hand near board and low resolution tilted room view, stack counts ambiguous",
   4500:"hand moving a checker, mid move, low resolution tilted room view",
   5400:"low resolution tilted room view, stack counts ambiguous, not guessed"}),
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
        q=src["corners"]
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
            "usability_notes":("new pristine source iter13, physical board, "+src["appearance"]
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
                "board_corners_px":src["corners"],"tray_side":"both",
                "image_size_px":src["size"],"iteration":13,"board_orientation":src["orient"],
                "notes":"iter13 pristine held out, manual inner field corners from tick grid overlay, positive is higher luminance set, sign evidence in sign-evidence-iter13.json, training workers must not use",
                "positive_is_lighter":True})
            manifest_rows.append({"source_id":sid,"kind":"frame",
                "url":"https://www.youtube.com/watch?v=%s&t=%ds"%(sid,t),
                "timestamp_in_video_s":t,"license":"unknown, local eval only",
                "board_type":src["board_type"],"usability_notes":"labeled","local_path":path})
        for t,reason in sorted(src["quarantined"].items()):
            path=frame_path(sid,t);assert os.path.exists(path),path
            label_rows.append({"status":"quarantined","source_id":sid,"frame_path":path,
                "timestamp_in_video_s":t,"iteration":13,"reason":reason,
                "board_orientation":src["orient"]})
            manifest_rows.append({"source_id":sid,"kind":"frame",
                "url":"https://www.youtube.com/watch?v=%s&t=%ds"%(sid,t),
                "timestamp_in_video_s":t,"license":"unknown, local eval only",
                "board_type":src["board_type"],"usability_notes":"quarantined","local_path":path})
    with open(os.path.join(HERE,"labels-additions-iter13.jsonl"),"w") as f:
        for r in label_rows: f.write(json.dumps(r,ensure_ascii=False)+"\n")
    with open(os.path.join(HERE,"manifest-additions-iter13.jsonl"),"w") as f:
        for r in manifest_rows: f.write(json.dumps(r,ensure_ascii=False)+"\n")
    with open(os.path.join(HERE,"sign-evidence-iter13.json"),"w") as f:
        json.dump({"iteration":13,"convention":"positive_is_lighter, positive is the higher luminance checker set","sources":evidence},f,indent=2,ensure_ascii=False)
    lab=sum(1 for r in label_rows if r["status"]=="labeled")
    quar=sum(1 for r in label_rows if r["status"]=="quarantined")
    print("labeled",lab,"quarantined",quar,"sources",len(SOURCES))
    for sid,ev in evidence.items():
        print(sid,ev["positive_color"],ev["positive"]["median_y709"],"vs",ev["negative_color"],ev["negative"]["median_y709"],"gap",ev["median_gap_y709"],
              "pos_range",ev["positive"]["min_y709"],ev["positive"]["max_y709"],
              "neg_range",ev["negative"]["min_y709"],ev["negative"]["max_y709"])
    import hashlib
    for fn in ["labels-additions-iter13.jsonl","manifest-additions-iter13.jsonl","sign-evidence-iter13.json"]:
        print(fn,hashlib.md5(open(os.path.join(HERE,fn),"rb").read()).hexdigest())

if __name__=="__main__": main()
