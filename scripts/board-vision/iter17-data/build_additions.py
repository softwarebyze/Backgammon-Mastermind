#!/usr/bin/env python3
"""Iteration 17 pristine sources: freeze labels, corners, sign evidence.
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
 "5MON9RTEP_k":dict(title="UK Open 2017 Masters Final Steve Bibby vs Yan Kit Chan",channel="The UK Backgammon Federation",duration_s=8860,board_type="broadcast",pos="yellow",neg="black",size=[1280,720],
  appearance="hard, dark gray field, black and white points, yellow vs black checkers, glare on field, player insets and clock not used",
  orient=orient(5,"overhead broadcast, fixed camera, insets and clock ignored"),
  labeled={900:L([1,0,0,1,0,-6,-3,-3,0,0,0,2],[0,0,-1,0,2,4,2,2,1,0,0,-2]),
   2700:L([0,1,0,2,-2,-4,-2,-2,0,0,0,2],[0,1,0,3,2,2,-2,2,-1,0,0,-2]),
   4500:L([0,-2,-3,-1,-3,-2,0,0,0,0,2,2],[2,1,2,-2,2,2,0,2,0,0,0,-2])},
  quarantined={600:"hand occluding top stacks, mid move",1200:"hands occluding bottom and right stacks, mid move",1800:"hands occluding top right and bottom stacks",3600:"arm occluding center and bottom stacks",5400:"hand holding checker at bottom right, mid move",6300:"hands occluding bottom stacks",7200:"hands occluding top right and bottom stacks",8100:"hand occluding top right stacks, mid move"}),
 "Z-xqCWmIwBI":dict(title="FINAL Erkul Sen and Jakob Garal, FM Backgammon Organization",channel="FM Backgammon Organization",duration_s=3866,board_type="broadcast",pos="cream",neg="maroon",size=[1920,1080],
  appearance="hard, dark wood field, orange and pale wood points, cream vs glossy maroon checkers, player inset score and clock not used",
  orient=orient(5,"overhead broadcast, fixed camera, inset score and clock ignored"),
  labeled={600:L([3,3,1,3,-2,3,0,0,0,0,0,0],[0,0,-2,-4,-3,-3,-1,0,0,0,0,0],borne=(2,0),inf=True),
   900:L([0,1,2,0,-2,3,0,3,4,0,0,-2],[0,-2,-3,0,0,-3,-2,-1,0,0,0,2]),
   1200:L([-1,0,2,0,0,5,0,2,-1,2,0,-5],[-1,-2,0,2,0,-3,0,-2,0,0,0,2]),
   2700:L([6,3,0,0,0,0,0,0,-1,0,0,0],[-2,-3,-2,1,-4,-3,1,0,0,0,0,0],borne=(4,0),inf=True)},
  quarantined={1800:"hand over bottom right points and borne off inferred, mid move risk",3300:"hand holding checker at top right, mid move",3600:"arm occluding left half stacks"}),
 "ij4Je8qkEcQ":dict(title="2018 Cherry Blossom Championship Division Final Roberto Litzenberger vs Chris Trencher",channel="U.S. Backgammon Federation - USBGF",duration_s=4214,board_type="broadcast",pos="cream",neg="red",size=[1280,720],
  appearance="hard, cream field, red and tan points, cream vs red checkers with red points matching red set, score and clock not used",
  orient=orient(5,"overhead broadcast, fixed camera, score and clock ignored"),
  labeled={900:L([0,0,0,0,0,0,-2,-4,-2,-4,0,0],[0,0,0,0,0,0,3,3,3,2,1,0],borne=(3,3),inf=True),
   1800:L([0,0,0,0,-2,0,-4,-2,-3,3,0,-2],[-1,0,1,0,2,2,2,3,-1,0,2,0]),
   2400:L([0,0,0,0,-2,0,-3,-3,-2,-1,-2,0],[0,0,0,0,0,0,2,5,-2,2,2,3],bar=(1,0))},
  quarantined={1200:"arm occluding top and bottom stacks, mid move",3000:"paper and hand occluding right half stacks",3600:"arm occluding left stacks, mid move",3900:"hand occluding top center and bar area, mid move"}),
 "KkufI2akRvk":dict(title="Backgammon 2018 ABT Final Tampa Florida",channel="Cafe Cafe Backgammon",duration_s=3042,board_type="broadcast",pos="white",neg="black",size=[640,480],
  appearance="hard, low resolution 640x480, gray field, orange and black points, white vs black checkers, tilted perspective, top row cropped, score not used",
  orient=orient(15,"tilted overhead, perspective quad corners, score ignored"),
  labeled={900:L([0,0,-2,0,2,3,3,3,0,0,0,-2],[0,0,-3,2,-2,-2,0,-2,-2,0,0,2]),
   1200:L([0,0,0,0,1,-1,5,1,2,-2,0,-4],[0,0,0,-1,2,-3,0,-3,0,-1,0,3],bar=(1,0))},
  quarantined={1800:"hand occluding bottom right stacks",2100:"hand occluding right half stacks, mid move",2400:"arm occluding left stacks, mid move",2700:"tall overlapping black stacks at bottom left, count ambiguous in totals"}),
 "lZRgRBuHNw0":dict(title="2017 NEBC Championships Final Marty Storer vs Albert Steg",channel="New England Backgammon Club",duration_s=4071,board_type="broadcast",pos="yellow",neg="green",size=[852,480],
  appearance="hard, low resolution 852x480 dim room light, cream field, green and dark points, yellow vs green marbled checkers, score not used",
  orient=orient(5,"overhead club camera, fixed framing, score ignored"),
  labeled={600:L([4,0,0,0,-2,0,-4,0,0,-2,0,2],[-5,-1,0,0,2,2,5,0,0,0,0,-1]),
   1200:L([1,0,0,0,-4,0,-5,-2,0,0,0,2],[-3,0,0,0,2,2,4,2,2,0,0,-1]),
   2400:L([3,0,0,0,-3,0,-4,-3,0,2,-1,0],[-3,0,0,0,2,2,2,2,2,0,-1,0]),
   3600:L([2,1,0,0,-2,-2,-2,1,-2,-1,0,0],[0,0,2,0,3,-2,5,1,0,-3,0,0],bar=(0,1))},
  quarantined={1800:"hand occluding right half stacks, mid move",3000:"arm occluding left half stacks, mid move"}),
 "CjozzNjM-x0":dict(title="Kazan backgammon tournament SUPERJACKPOT FINALS Azizov black Manukyan red",channel="Timur Azizov",duration_s=2428,board_type="broadcast",pos="red",neg="black",size=[1280,720],
  appearance="hard, dark green field, red and white points, red vs black checkers, board long axis vertical in image, score clock and rack not used",
  orient={"home_board_side":"unknown","camera_tilt_deg_est":5,"camera_tilt_source":"visual_estimate","image_aspect":"landscape","board_rotation_deg_est":90,"near_edge":"unknown","tray_side":"both","orientation_confidence":"medium","notes":"overhead broadcast, board long axis vertical in image, canonical corners in TL TR BR BL order with original image coordinates so canonical TL is image bottom left, labels read from rotated crops, score clock and rack ignored"},
  labeled={300:L([-4,0,-1,0,0,3,3,3,-1,0,0,0],[2,-1,0,0,-2,0,-2,-2,0,-2,0,1],bar=(1,0),borne=(2,0),inf=True),
   1050:L([-2,0,-2,0,0,1,3,0,3,0,2,0],[3,0,0,0,-2,0,-5,1,-2,-1,-1,0],borne=(2,0),inf=True)},
  quarantined={150:"hand occluding top stacks, mid move",450:"arm occluding top and right stacks, mid move",600:"hand holding checker at top right, mid move",750:"hands occluding left and bottom right stacks",900:"arm occluding top left corner stacks",1200:"arm occluding center and bottom stacks, mid move",1500:"hand occluding top left stacks, mid move",1800:"hand occluding right half stacks, mid move",2100:"hand occluding left half stacks, mid move"}),
 "tIwDcw01D_k":dict(title="Swedish Open FINAL Laila Leonhardt vs Cyrus Vafa",channel="Backgammon News",duration_s=5442,board_type="broadcast",pos="cream",neg="dark blue",size=[1280,720],
  appearance="medium, navy field, pale blue and cream points, cream vs dark blue glossy checkers, older 720p broadcast, score and clock not used, board shifts right later in video",
  orient=orient(5,"overhead broadcast, per frame corner refits at 3600 and 4800, score and clock ignored"),
  labeled={600:L([-2,-3,-2,-2,0,-3,0,1,0,-1,0,0],[4,2,-1,4,0,2,0,2,0,-1,0,0]),
   1200:L([0,0,2,0,-2,-3,-2,-2,1,0,0,2],[1,0,2,2,-1,5,0,-2,0,0,0,-3]),
   3600:L([0,0,0,-1,-1,-5,2,-2,0,0,0,3],[-1,-1,0,0,2,5,0,2,0,1,0,-4]),
   4800:L([-5,-4,-2,0,0,0,0,0,0,0,-1,0],[-2,5,-1,4,3,0,0,0,0,0,0,0],borne=(3,0),inf=True)},
  quarantined={2400:"posters occluding center stacks"}),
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
        manifest_rows.append({"source_id":sid,"kind":"source","url":"https://www.youtube.com/watch?v="+sid,"title":src["title"],"channel":src["channel"],"license":"unknown, local eval only","board_type":src["board_type"],"usability_notes":("new pristine source iter17 hard mix, physical board, "+src["appearance"]+sign_note+", labels from physical board only, insets clocks score and analysis not used, held out, training workers must not use this source"),"local_path":os.path.join(DATA,sid),"duration_s":src["duration_s"]})
        for t,lab0 in sorted(src["labeled"].items()):
            lab=effective_lab(src,lab0); path=frame_path(sid,t); points=list(reversed(lab["bottom"]))+list(lab["top"])
            pos_total=sum(v for v in points if v>0)+lab["bar"][0]+lab["borne"][0]
            neg_total=sum(-v for v in points if v<0)+lab["bar"][1]+lab["borne"][1]
            assert (pos_total,neg_total)==(15,15),(sid,t,pos_total,neg_total)
            label_rows.append({"status":"labeled","source_id":sid,"frame_path":path,"timestamp_in_video_s":t,"positive_color":src["pos"],"negative_color":src["neg"],"points":points,"bar":{"positive":lab["bar"][0],"negative":lab["bar"][1]},"borne_off":{"positive":lab["borne"][0],"negative":lab["borne"][1]},"borne_off_inferred":lab["inf"],"totals_check":{"positive":15,"negative":15},"board_corners_px":corners_for(sid,t),"tray_side":"both","image_size_px":src["size"],"iteration":17,"board_orientation":src["orient"],"notes":"iter17 pristine held out, manual inner field corners from tick grid overlay, positive is higher luminance set, sign evidence in sign-evidence-iter17.json, training workers must not use","positive_is_lighter":True})
            manifest_rows.append({"source_id":sid,"kind":"frame","url":"https://www.youtube.com/watch?v=%s&t=%ds"%(sid,t),"timestamp_in_video_s":t,"license":"unknown, local eval only","board_type":src["board_type"],"usability_notes":"labeled","local_path":path})
        for t,reason in sorted(src["quarantined"].items()):
            path=frame_path(sid,t)
            label_rows.append({"status":"quarantined","source_id":sid,"frame_path":path,"timestamp_in_video_s":t,"iteration":17,"reason":reason,"board_orientation":src["orient"]})
            manifest_rows.append({"source_id":sid,"kind":"frame","url":"https://www.youtube.com/watch?v=%s&t=%ds"%(sid,t),"timestamp_in_video_s":t,"license":"unknown, local eval only","board_type":src["board_type"],"usability_notes":"quarantined","local_path":path})
    with open(os.path.join(HERE,"labels-additions.jsonl"),"w") as f:
        for r in label_rows: f.write(json.dumps(r,ensure_ascii=False)+"\n")
    with open(os.path.join(HERE,"manifest-additions.jsonl"),"w") as f:
        for r in manifest_rows: f.write(json.dumps(r,ensure_ascii=False)+"\n")
    with open(os.path.join(HERE,"sign-evidence-iter17.json"),"w") as f:
        json.dump({"iteration":17,"convention":"positive_is_lighter, positive is the higher luminance checker set","sources":evidence},f,indent=2,ensure_ascii=False)
    print("labeled",sum(1 for r in label_rows if r["status"]=="labeled"),"quarantined",sum(1 for r in label_rows if r["status"]=="quarantined"),"sources",len(SOURCES))
    for sid,ev in evidence.items(): print(sid,ev["positive_color"],ev["positive"]["median_y709"],"vs",ev["negative_color"],ev["negative"]["median_y709"],"gap",ev["median_gap_y709"],"pos_range",ev["positive"]["min_y709"],ev["positive"]["max_y709"],"neg_range",ev["negative"]["min_y709"],ev["negative"]["max_y709"])
    for fn in ["labels-additions.jsonl","manifest-additions.jsonl","sign-evidence-iter17.json","corners.py"]:
        print(fn,hashlib.md5(open(os.path.join(HERE,fn),"rb").read()).hexdigest())
if __name__=="__main__": main()
