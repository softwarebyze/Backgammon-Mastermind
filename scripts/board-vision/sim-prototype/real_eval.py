#!/usr/bin/env python3
"""Evaluate sim-prototype MLP on labeled real frames with manual corners.

Manual field corners (TL,TR,BR,BL in image pixels) per source, estimated
from grid overlays. Field quad is warped to prototype field rect
(24,20)-(312,250) on a 360x270 canvas; tray strips see blank canvas, so
borne-off is assessed only via totals completion, not tray reading.
Prototype strip order: top points L->R, bottom points L->R, bar top,
bar bottom, tray top, tray bottom. Positive = light checkers in model.
Label convention: points[0]=point1 bottom right ... points[11]=bottom
left, points[12]=top left ... points[23]=top right.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.expanduser("~/workspace/board-vision-sim-loop/sim-prototype"))
import prototype as P

CORNERS = {
    "PPu38oxZNaE": [(238,42),(868,42),(868,668),(238,668)],
    "cKO7bBCb7II": [(295,35),(1090,35),(1090,675),(295,675)],
    "rACn3XKLOMM": [(365,35),(1055,35),(1055,675),(365,675)],
    "6KkgZf582ro": [(275,15),(970,15),(970,700),(275,700)],
    "a-NjHUOIo8w": [(445,65),(1085,65),(1085,650),(445,650)],
    "Tavli_Board_with_slots_jpg.jpg": [(255,105),(995,105),(995,800),(255,800)],
    "Tavli_Board_without_slots_traditional_1960s_jpg.jpg": [(185,125),(1065,125),(1065,975),(185,975)],
}
# sign: +1 if label positive color is the lighter checker, else -1
LIGHT_POSITIVE = {"white", "red"}  # red vs black/brown: red is lighter

def warp(path, corners):
    im = Image.open(path).convert("RGB")
    dst = [(24,20),(312,20),(312,250),(24,250)]
    coeffs = P.perspective_coeffs(dst, corners)
    canvas = Image.new("RGB", (P.W, P.H), (110, 96, 74))
    warped = im.transform((P.W, P.H), Image.PERSPECTIVE, coeffs, resample=Image.BILINEAR)
    mask = Image.new("L", (P.W, P.H), 0)
    ImageDraw.Draw(mask).rectangle([24,20,312,250], fill=255)
    canvas.paste(warped, (0,0), mask)
    return np.asarray(canvas)

def label_strips(r):
    """28 prototype-order signed counts, positive = label positive color."""
    pts = r["points"]
    strips = [0]*28
    for i in range(12):
        strips[i] = pts[12+i]      # top L->R = points 13..24
        strips[12+i] = pts[11-i]   # bottom L->R = points 12..1
    strips[24] = r["bar"]["positive"]
    strips[25] = -r["bar"]["negative"]
    strips[26] = r["borne_off"]["positive"]
    strips[27] = -r["borne_off"]["negative"]
    return strips

def main():
    labels_path = os.path.expanduser(
        "~/workspace/goals/backgammon-mastermind-board-scanner/hidden_files/real-eval-labels.jsonl")
    rows = [json.loads(l) for l in open(labels_path)]
    lab = [r for r in rows if r.get("status") == "labeled"]
    d = np.load(os.path.expanduser("~/workspace/board-vision-sim-loop/sim-prototype/model.npz"))
    model = P.MLP(np.random.default_rng(0), hidden=160)
    model.w1, model.b1, model.w2, model.b2 = d["w1"], d["b1"], d["w2"], d["b2"]

    os.makedirs("/tmp/iter2/warped", exist_ok=True)
    results = []
    for r in lab:
        key = os.path.basename(r["frame_path"]) if r["source_id"] == "wikimedia-commons" else r["source_id"]
        corners = r.get("board_corners_px") or r.get("board_corners") or CORNERS.get(key)
        if corners is None:
            print("NO CORNERS", r["source_id"], r["frame_path"]); continue
        arr = warp(r["frame_path"], [tuple(c) for c in corners])
        # alignment overlay
        ov = Image.fromarray(arr); dr = ImageDraw.Draw(ov)
        for cx in P.POINT_CENTERS_X:
            dr.line([(cx,20),(cx,250)], fill=(255,0,255))
        dr.line([(P.BAR_X,20),(P.BAR_X,250)], fill=(0,255,255))
        ov.save(f"/tmp/iter2/warped/{r['source_id']}-{os.path.basename(r['frame_path'])}")
        feats = P.extract_features(arr)[None]
        probs = P.predict_boards(model, feats)[0]
        pred = probs.argmax(axis=1) - P.LABEL_OFFSET
        conf = probs.max(axis=1)
        sign = 1 if r["positive_color"] in LIGHT_POSITIVE else -1
        # model positive=light; convert pred to label-positive space.
        # Bar/tray strips are side-specific: bar top strip holds light
        # checkers in training. If label positive is dark, swap bar pair.
        pred_lab = pred * sign
        if sign < 0:
            pred_lab[24], pred_lab[25] = -pred[25], -pred[24]
            pred_lab[26], pred_lab[27] = -pred[27], -pred[26]
        truth = np.array(label_strips(r))
        results.append(dict(source=r["source_id"], frame=os.path.basename(r["frame_path"]),
                            pred=pred_lab.tolist(), truth=truth.tolist(),
                            conf=[round(float(c),3) for c in conf],
                            pos_color=r["positive_color"], neg_color=r["negative_color"]))
    json.dump(results, open("/tmp/iter2/real-results-v1.json","w"), indent=1)

    def metrics(res, name):
        if not res: return
        pred = np.array([x["pred"] for x in res]); truth = np.array([x["truth"] for x in res])
        conf = np.array([x["conf"] for x in res])
        # points+bar only (26 strips); tray blank in warp
        wrong = pred[:, :26] != truth[:, :26]
        exact = ~wrong.any(axis=1)
        # totals completion for borne-off: exact if points+bar exact and
        # inferred borne-off matches (true by construction when totals 15)
        pos_tot = np.where(pred[:,:26] > 0, pred[:,:26], 0).sum(axis=1)
        neg_tot = np.where(pred[:,:26] < 0, -pred[:,:26], 0).sum(axis=1)
        totals_ok = (pos_tot <= 15) & (neg_tot <= 15)
        confident = (conf[:, :26].mean(axis=1) >= 0.90) & (conf[:, :26].min(axis=1) >= 0.75)
        wrong_conf = totals_ok & confident & ~exact & (pos_tot + (15-pos_tot) == 15)
        # wrong-confident stricter: predicted points+bar already totals 15/15 with no borne-off needed is rare; use confident+wrong
        decline = conf[:, :26].min(axis=1) < 0.6
        print(f"{name}: n={len(res)} exact_pts_bar={exact.mean():.3f} ({exact.sum()}/{len(res)}) "
              f"per_point={1-wrong[:,:24].mean():.3f} per_strip26={1-wrong.mean():.3f} "
              f"mean_corrections={wrong.sum(axis=1).mean():.2f} "
              f"mean_abs_err={np.abs(pred[:,:26]-truth[:,:26]).mean():.3f} "
              f"decline_minconf0.6={decline.mean():.3f} "
              f"exact_accepted={(exact[~decline].mean() if (~decline).any() else float('nan')):.3f} "
              f"confident_wrong={int((confident & ~exact).sum())}")
        return exact
    metrics(results, "ALL")
    from collections import defaultdict
    by = defaultdict(list)
    for x in results: by[x["source"]].append(x)
    for s in sorted(by): metrics(by[s], s)
    for x in results:
        wrong = [i for i in range(26) if x["pred"][i] != x["truth"][i]]
        print(x["source"], x["frame"], "wrong_strips", wrong,
              "pred", [x["pred"][i] for i in wrong], "truth", [x["truth"][i] for i in wrong],
              "minconf", min(x["conf"][:26]))

if __name__ == "__main__":
    main()
