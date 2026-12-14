#!/usr/bin/env python3
"""Iteration 15 pristine sources: freeze labels, corners, sign evidence.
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
 "RgpswdJGf6E":dict(title="Australian Backgammon Championships 2026 | FINAL DAY",channel="ANZBGF",duration_s=23777,board_type="broadcast",pos="white",neg="red",size=[1920,1080],
  appearance="two boards in one video, black field with green and yellow points and white vs red checkers in Last Chance and Open Final segments, light field with red and black points and cream vs red checkers in Masters Final segment, per segment manual corners, room inset and score not used",
  orient=orient(5,"overhead broadcast, fixed camera per segment, two boards and framings, inset and score ignored"),
  labeled={1800:L([0,-2,0,2,2,3,-3,2,0,0,2,0],[0,-2,1,0,0,-2,-3,-3,0,0,0,3]),
   9000:L(START_TOP,START_BOT),12600:L([0,-1,-4,-3,-1,-3,0,0,0,0,0,0],[0,0,1,2,5,6,0,0,0,0,1,0],borne=(0,3),inf=True),
   14400:L([-2,-2,2,-3,-3,-3,0,-2,0,0,0,0],[5,5,3,0,0,0,0,0,0,0,0,0]),
   16200:L(START_TOP,START_BOT),18000:L(START_TOP,START_BOT),19800:L(START_TOP,START_BOT)},
  quarantined={3600:"arm occluding top and bottom stacks, mid move",10800:"hand holding a checker over right half, mid move",21600:"arm occluding top left stacks, white checker on bar area mid move"}),
 "NEJlUrEfXFE":dict(title="WBGF Individual  Championship 2022 - Final - Jörgen Granstedt vs Patrick Didisheim",channel="gls_backgammon",duration_s=10848,board_type="broadcast",pos="white",neg="red",size=[1920,1080],
  appearance="cream field, red and black points, red case, white vs red checkers, overhead broadcast, side panel and clock not used",
  orient=orient(5,"overhead broadcast, fixed camera, side panel ignored"),
  labeled={900:L([2,0,0,0,-2,0,-2,-3,-2,1,0,1],[-4,-1,1,0,0,2,2,0,2,0,2,2],bar=(0,1)),
   1800:L([0,0,0,0,-1,0,-4,-3,-3,-2,-1,0],[0,0,0,0,0,0,0,0,0,0,4,1],bar=(0,1),borne=(10,0),inf=True),
   2700:L([0,-1,0,0,-4,-2,-3,-3,0,2,0,0],[0,2,0,0,0,0,3,3,-2,2,1,2]),
   7200:L([-1,0,-2,0,-2,0,-2,-2,3,-2,0,0],[-3,0,0,1,2,0,3,2,1,3,0,-1]),
   9600:L([5,0,0,0,-3,0,-5,0,0,0,0,2],[-5,0,0,0,3,0,5,0,0,0,-2,0]),
   10200:L([0,0,0,0,0,0,-2,0,-3,-1,-3,-2],[0,0,0,0,0,0,0,2,3,1,2,0],borne=(7,4),inf=True)},
  quarantined={4500:"arm occluding top right stacks",5400:"arm occluding left half stacks",6300:"dice cups occluding stacks and white checker position ambiguous"}),
 "d1bnF87b-co":dict(title="21st Cyprus Open - Fuat Erdağ (Black) vs. Eva Zizkova (Czech Republic) (Red)",channel="Ibrahim Karaca",duration_s=4648,board_type="broadcast",pos="black",neg="maroon",flip=True,size=[1920,1080],
  appearance="dark charcoal field, red and white points, black vs maroon checkers, luminance near tie so positive is black by median center sample, overhead broadcast, clock and score not used",
  orient=orient(5,"overhead broadcast, fixed camera"),
  labeled={300:L([-1,2,0,3,2,3,0,2,0,0,0,0],[0,-3,-2,2,0,-3,-2,-2,0,-2,0,0],bar=(1,0)),
   900:L([-1,0,0,2,-1,3,0,4,0,0,2,-4],[0,0,0,0,-2,-3,-2,-2,0,1,0,3]),
   2400:L([2,1,2,2,0,3,0,3,0,0,0,0],[0,-2,0,2,0,-5,-2,-2,-2,-2,0,0]),
   3000:L([-1,-1,2,2,0,3,0,-1,0,2,0,-2],[0,-1,0,-3,2,-3,0,-3,2,0,0,2]),
   3300:L([2,-2,-1,2,0,3,0,5,0,0,0,2],[0,-2,-2,-3,0,-4,0,-1,0,0,0,1])},
  quarantined={1800:"hand occluding bottom left stacks",3900:"hand occluding top right black stack, mid move",4200:"hand and cup occluding bottom right stacks"}),
 "F12tRMaLh6w":dict(title="第44回日本選手権 決勝 Michael Dyett  vs Robin Swaffield vol.2",channel="日本バックギャモン協会 Japan Backgammon Society",duration_s=10800,board_type="broadcast",pos="black",neg="red",flip=True,size=[1280,720],
  appearance="tan field, red and black points, black vs red glossy checkers, black highlights give higher median luminance so positive is black, overhead broadcast, clock and score not used, corners refit from point centers",
  orient=orient(5,"overhead broadcast, fixed camera, corners refit from point centers after first tick overlay was offset"),
  labeled={1800:L([0,0,1,1,3,-5,0,-4,0,0,1,4],[-1,2,0,0,0,3,0,0,0,0,0,-5]),
   2700:L([0,-2,2,-2,0,-2,1,-2,-2,-1,0,4],[2,0,-1,0,2,2,2,0,0,0,0,-3]),
   6300:L([-2,0,0,-1,-2,-3,0,-3,0,0,0,5],[0,3,1,-2,0,3,0,3,0,0,0,-2]),
   7200:L([0,0,1,0,-2,-4,-4,0,0,0,0,2],[-2,-2,0,0,3,4,2,2,0,1,0,-1]),
   8100:L([1,0,0,0,-2,-5,0,-3,0,0,0,4],[-2,-1,2,2,0,3,0,3,0,0,0,-2])},
  quarantined={900:"hand occluding bottom right stacks",3600:"black totals reach 14 with no bar or borne off checker forced, not guessed",4500:"tall overlapping red stack count ambiguous",5400:"hand occluding top stacks and overlapping checkers",9000:"arm occluding left half stacks",9900:"bar checker count ambiguous, totals do not force a unique reading"}),
 "cjcjOWva6dg":dict(title="Frank Talbot (USA) (top) vs Milen Angelov (Bulgaria) 2023 Skopje Quater-finals 13pts",channel="Cafe Cafe Backgammon",duration_s=6503,board_type="broadcast",pos="red",neg="black",size=[1920,1080],
  appearance="cream field, blue and tan points, red vs black checkers, overhead broadcast, clock and score not used, corners refit from point centers",
  orient=orient(5,"overhead broadcast, fixed camera, corners refit from point centers after first tick overlay was offset"),
  labeled={900:L([-4,1,0,0,3,0,4,0,0,2,0,-1],[3,-1,0,0,-4,0,-5,0,1,0,0,1]),
   1800:L([-1,0,4,-2,0,-2,2,2,2,0,1,3],[0,-1,-1,0,0,0,-2,-2,-2,1,0,-2]),
   3600:L([0,0,0,2,0,2,2,2,-2,2,0,3],[0,0,0,0,2,0,0,0,-3,-4,-3,0],borne=(0,3),inf=True),
   5400:L([0,0,0,1,0,0,5,2,3,2,0,0],[0,0,0,0,0,0,-2,-2,0,-5,2,-3],borne=(0,3),inf=True)},
  quarantined={2700:"hand occluding top left stacks",4500:"hands occluding top right and bottom left stacks",6000:"hand holding a checker at bottom left, mid move"}),
 "IwP7BbEWhzA":dict(title="WBF Master Final of the Austrian Backgammon Open 2019",channel="WBF WBF",duration_s=11322,board_type="broadcast",pos="cream",neg="red",size=[854,480],
  appearance="dark field, red and teal points, wood case, cream vs red checkers, low resolution overhead broadcast with slight perspective, quad corners refit, clock and score not used",
  orient=orient(8,"overhead broadcast, slight perspective, quad corners refit from point centers"),
  labeled={900:L([2,0,0,0,-3,2,-2,-2,-2,0,0,0],[-4,0,0,0,0,3,2,2,3,-2,1,0]),
   1800:L([0,0,0,0,-2,-2,-3,-2,-2,2,0,-2],[0,0,0,0,0,2,4,2,-2,2,2,1]),
   4500:L([3,0,1,0,-3,0,-5,0,0,0,0,1],[-3,1,0,0,2,2,3,2,0,-1,-1,0],borne=(0,2),inf=True),
   5400:L([3,0,0,0,-4,1,-5,0,0,0,0,1],[-4,-1,1,0,0,4,5,0,0,0,0,-1]),
   8100:L([0,0,0,0,0,0,-3,-3,-3,-3,0,0],[0,0,0,0,2,0,3,2,-3,3,3,2])},
  quarantined={2700:"cream totals reach 14, missing checker not forced",3600:"hand occluding bottom stacks, mid move",7200:"hand occluding top right, bearoff end",9000:"cream totals reach 14, missing checker not forced",9900:"arm occluding top right stacks, mid move"}),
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
        manifest_rows.append({"source_id":sid,"kind":"source","url":"https://www.youtube.com/watch?v="+sid,"title":src["title"],"channel":src["channel"],"license":"unknown, local eval only","board_type":src["board_type"],"usability_notes":("new pristine source iter15, physical board, "+src["appearance"]+sign_note+", labels from physical board only, insets clocks score and analysis not used, held out, training workers must not use this source"),"local_path":os.path.join(DATA,sid),"duration_s":src["duration_s"]})
        for t,lab0 in sorted(src["labeled"].items()):
            lab=effective_lab(src,lab0); path=frame_path(sid,t); points=list(reversed(lab["bottom"]))+list(lab["top"])
            pos_total=sum(v for v in points if v>0)+lab["bar"][0]+lab["borne"][0]
            neg_total=sum(-v for v in points if v<0)+lab["bar"][1]+lab["borne"][1]
            assert (pos_total,neg_total)==(15,15),(sid,t,pos_total,neg_total)
            label_rows.append({"status":"labeled","source_id":sid,"frame_path":path,"timestamp_in_video_s":t,"positive_color":src["pos"],"negative_color":src["neg"],"points":points,"bar":{"positive":lab["bar"][0],"negative":lab["bar"][1]},"borne_off":{"positive":lab["borne"][0],"negative":lab["borne"][1]},"borne_off_inferred":lab["inf"],"totals_check":{"positive":15,"negative":15},"board_corners_px":corners_for(sid,t),"tray_side":"both","image_size_px":src["size"],"iteration":15,"board_orientation":src["orient"],"notes":"iter15 pristine held out, manual inner field corners from tick grid overlay, positive is higher luminance set, sign evidence in sign-evidence-iter15.json, training workers must not use","positive_is_lighter":True})
            manifest_rows.append({"source_id":sid,"kind":"frame","url":"https://www.youtube.com/watch?v=%s&t=%ds"%(sid,t),"timestamp_in_video_s":t,"license":"unknown, local eval only","board_type":src["board_type"],"usability_notes":"labeled","local_path":path})
        for t,reason in sorted(src["quarantined"].items()):
            path=frame_path(sid,t)
            label_rows.append({"status":"quarantined","source_id":sid,"frame_path":path,"timestamp_in_video_s":t,"iteration":15,"reason":reason,"board_orientation":src["orient"]})
            manifest_rows.append({"source_id":sid,"kind":"frame","url":"https://www.youtube.com/watch?v=%s&t=%ds"%(sid,t),"timestamp_in_video_s":t,"license":"unknown, local eval only","board_type":src["board_type"],"usability_notes":"quarantined","local_path":path})
    with open(os.path.join(HERE,"labels-additions.jsonl"),"w") as f:
        for r in label_rows: f.write(json.dumps(r,ensure_ascii=False)+"\n")
    with open(os.path.join(HERE,"manifest-additions.jsonl"),"w") as f:
        for r in manifest_rows: f.write(json.dumps(r,ensure_ascii=False)+"\n")
    with open(os.path.join(HERE,"sign-evidence-iter15.json"),"w") as f:
        json.dump({"iteration":15,"convention":"positive_is_lighter, positive is the higher luminance checker set","sources":evidence},f,indent=2,ensure_ascii=False)
    print("labeled",sum(1 for r in label_rows if r["status"]=="labeled"),"quarantined",sum(1 for r in label_rows if r["status"]=="quarantined"),"sources",len(SOURCES))
    for sid,ev in evidence.items(): print(sid,ev["positive_color"],ev["positive"]["median_y709"],"vs",ev["negative_color"],ev["negative"]["median_y709"],"gap",ev["median_gap_y709"],"pos_range",ev["positive"]["min_y709"],ev["positive"]["max_y709"],"neg_range",ev["negative"]["min_y709"],ev["negative"]["max_y709"])
    for fn in ["labels-additions.jsonl","manifest-additions.jsonl","sign-evidence-iter15.json","corners.py"]:
        print(fn,hashlib.md5(open(os.path.join(HERE,fn),"rb").read()).hexdigest())
if __name__=="__main__": main()
