#!/usr/bin/env python3
"""Build iter10 pristine additions plus Africa sign correction patch.
No em dashes. Labels frozen before any first evaluation.
top = points 13..24 left to right. bottom = points 12..1 left to right.
points array = reversed(bottom) + top.
Positive is the higher luminance set in every row, verified by
per-checker or center luminance sampling, positive_is_lighter true.
Manual corners are inner playing field corners per source, TL TR BR BL,
from gradient projection peaks, bar spine and rect center agreement,
and canonical tick grid overlays in overlays/.
Labels were read from the physical board only; digital insets, analysis
panels, move lists, and pip counts were not used.
Outputs (proposed, coordinator merges; canonical files not edited):
  labels-patch-proposed-iter10.jsonl (2 Africa replacement rows plus
    new labeled and quarantined rows)
  manifest-additions-iter10.jsonl (new source and frame rows plus one
    qmzJObOuKb4 source correction row)
"""
import json, os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = "/home/hatch/workspace/board-vision-sim-loop/data"
CANON_LABELS = ("/home/hatch/workspace/goals/"
                "backgammon-mastermind-board-scanner/hidden_files/"
                "real-eval-labels.jsonl")
CANON_MANIFEST = ("/home/hatch/workspace/goals/"
                  "backgammon-mastermind-board-scanner/hidden_files/"
                  "data-manifest.jsonl")

SOURCES = {
 "XQmuMnjjR90": dict(
  title="FINAL Arabian Grand Prix 2025 Mochy vs Tobias Hellwag",
  channel="Mochy Backgammon", duration_s=4029,
  notes="new source iter10, overhead physical board, pale pink field "
        "with red and navy points and printed federation logos, "
        "white pearl vs light blue marbled checkers, white is the "
        "higher luminance set by center sample (Y709 about 190-223 "
        "vs blue about 118-155), clock left, player insets and "
        "analysis panel right not used for labels",
  corners=[[360, 180], [1180, 180], [1180, 978], [360, 978]],
  pos="white", neg="blue"),
 "ZkEgDExAYUs": dict(
  title="FINAL Jonas Ralf vs Arash Afrouziyan 22nd Cyprus Open",
  channel="FM Backgammon Organization", duration_s=5586,
  notes="new source iter10, overhead physical wooden board, tan "
        "field and points, yellow translucent vs black checkers "
        "with silver rims, yellow is the higher luminance set by "
        "center sample (Y709 about 133-136 vs black about 56), "
        "clock left, analysis panel right not used for labels",
  corners=[[293, 185], [1067, 185], [1067, 855], [293, 855]],
  pos="yellow", neg="black"),
 "qqtPfwSsb0c": dict(
  title="Backgammon Belgrade Open Final Day 3",
  channel="Backgammon Belgrade", duration_s=6316,
  notes="new source iter10, overhead physical board, cream field "
        "with grey and tan points and printed Belgrade Open logos, "
        "grey metal vs brown checkers with silver rims, grey is "
        "the higher luminance set by per-checker center sample on "
        "all 30 checkers in two frames (median Y709 grey 100.4 and "
        "103.6 vs brown 95.7 and 95.1, ranges overlap, close pair "
        "flag), clock right, player insets right not used",
  corners=[[365, 195], [1095, 195], [1095, 885], [365, 885]],
  pos="grey", neg="brown"),
 "iNxNg_PUlDU": dict(
  title="Backgammon Festival Aachen Final Day",
  channel="Backgammon Festival", duration_s=25972,
  notes="new source iter10 attempted, overhead physical board in "
        "match segments, black field with cream and copper points, "
        "cream vs black marbled checkers, cream is the higher "
        "luminance set by center sample (Y709 about 219-243 vs "
        "black about 67), but stream also contains digital XG "
        "board segments and cathedral break cards, clock right, "
        "move list right not used for labels",
  corners=[[650, 215], [1445, 215], [1445, 880], [650, 880]],
  pos="cream", neg="black"),
}
# (source, t, top13-24, bottom12-1 LR, bar_pos, bar_neg, off_pos,
#  off_neg, note)
LABELED = [
 ("XQmuMnjjR90", 600, [0,3,2,2,1,3,2,0,1,0,0,-1],
  [0,1,-2,-2,0,-3,-2,-2,-1,0,-2,0], 0, 0, 0, 0,
  "all 30 checkers on board"),
 ("XQmuMnjjR90", 1200, [-2,0,0,1,2,3,2,0,0,0,0,-3],
  [1,-1,-2,0,-2,-4,0,-1,0,0,0,5], 1, 0, 0, 0,
  "white bar 1 visible on bar spine, cube on board not occluding "
  "stacks"),
 ("XQmuMnjjR90", 1800, [1,4,0,0,1,1,0,0,0,0,0,0],
  [0,-1,0,-1,-3,-2,0,0,0,0,0,0], 0, 0, 8, 8,
  "bearoff race, 7 white and 7 blue on board, borne off 8 each by "
  "remainder with bar empty and visible and borne off checkers "
  "visible outside the field"),
 ("XQmuMnjjR90", 2400, [0,0,0,-2,-2,5,2,2,0,0,0,-3],
  [1,0,0,2,-2,-3,0,-3,0,0,1,2], 0, 0, 0, 0,
  "all 30 checkers on board"),
 ("ZkEgDExAYUs", 900, [-2,0,-2,-2,-2,-3,0,-2,0,0,-2,1],
  [0,0,2,3,3,2,0,3,0,0,0,0], 1, 0, 0, 0,
  "yellow bar 1 visible on bar hinge"),
 ("ZkEgDExAYUs", 1800, [2,0,0,0,0,-5,0,-3,0,0,-1,5],
  [-1,0,2,-1,0,4,0,2,0,0,0,-4], 0, 0, 0, 0,
  "all 30 checkers on board"),
 ("ZkEgDExAYUs", 3600, [3,-4,-5,-4,2,0,0,0,0,0,0,3],
  [0,0,0,2,2,3,0,0,0,0,0,0], 0, 0, 0, 2,
  "black borne off 2 by remainder, bar empty and visible"),
 ("ZkEgDExAYUs", 4500, [2,1,-2,-2,0,-3,0,-1,0,0,-2,1],
  [-1,-1,0,2,0,4,0,3,1,0,1,-2], 0, 1, 0, 0,
  "black bar 1 visible on bar hinge"),
 ("qqtPfwSsb0c", 1800, [2,3,-3,-4,-3,-2,-2,-1,0,0,0,0],
  [5,2,3,0,0,0,0,0,0,0,0,0], 0, 0, 0, 0,
  "all 30 checkers on board, grey positive by per-checker "
  "luminance sample, close pair"),
 ("qqtPfwSsb0c", 5400, [1,0,0,2,0,-5,0,-3,0,-2,-2,4],
  [0,2,0,0,1,3,0,2,-1,0,0,-2], 0, 0, 0, 0,
  "all 30 checkers on board, grey positive by per-checker "
  "luminance sample, close pair"),
 ("qqtPfwSsb0c", 2400, [0,0,0,-2,-3,-2,-1,-1,0,0,-1,4],
  [-2,2,2,-1,0,3,2,1,0,0,0,-2], 1, 0, 0, 0,
  "grey bar 1 visible on bar spine, grey positive by per-checker "
  "luminance sample, close pair"),
 ("qqtPfwSsb0c", 4800, [0,1,0,2,-3,-3,-2,-3,0,0,-2,0],
  [0,0,1,0,3,4,0,3,0,1,0,-2], 0, 0, 0, 0,
  "fingers at bottom edge not occluding any stack, all 30 "
  "checkers on board, grey positive by per-checker luminance "
  "sample, close pair"),
 ("iNxNg_PUlDU", 23400, [4,0,0,0,-3,0,-4,2,-2,0,-1,0],
  [-4,0,0,0,3,0,2,3,0,0,0,-1], 1, 0, 0, 0,
  "cream bar 1 visible on bar spine, all 30 checkers on board"),
]
QUAR = [
 ("XQmuMnjjR90", 3000, "hand occluding bottom right stacks, "
  "mid move"),
 ("XQmuMnjjR90", 3600, "arm occluding bottom center and right "
  "stacks, mid move"),
 ("ZkEgDExAYUs", 2850, "arm and hand holding checker at bar, "
  "mid move, top left stacks occluded"),
 ("qqtPfwSsb0c", 900, "title card, no board visible"),
 ("qqtPfwSsb0c", 2700, "hand over top right points and grey "
  "totals need an inferred borne off, position uncertain"),
 ("qqtPfwSsb0c", 3750, "arm occluding center and bottom right "
  "stacks, mid move"),
 ("qqtPfwSsb0c", 4500, "arm and hand on bar occluding top "
  "center stacks, mid move"),
 ("iNxNg_PUlDU", 3600, "hand occluding top right stacks, "
  "mid move"),
 ("iNxNg_PUlDU", 7200, "digital XG board rendering segment, "
  "not a physical board"),
 ("iNxNg_PUlDU", 9000, "cathedral break card, no board visible"),
 ("iNxNg_PUlDU", 10800, "hand occluding bottom right stack and "
  "dice in motion, mid move"),
 ("iNxNg_PUlDU", 12600, "hand occluding top center stacks, "
  "mid move"),
 ("iNxNg_PUlDU", 14400, "arm occluding bottom center and right "
  "stacks, mid move"),
 ("iNxNg_PUlDU", 16200, "cathedral break card, no board visible"),
 ("iNxNg_PUlDU", 18000, "cathedral break card, no board visible"),
 ("iNxNg_PUlDU", 21600, "overlapping black stacks at top right, "
  "stack count uncertain by one checker"),
 ("iNxNg_PUlDU", 19800, "different zoomed camera framing, board "
  "cropped at right and bottom, corners not established"),
 ("ZkEgDExAYUs", 5100, "two hands in frame holding and moving "
  "checkers, mid move"),
]

def orient(size):
    return {"home_board_side": "unknown",
            "camera_tilt_deg_est": 5,
            "camera_tilt_source": "visual_estimate",
            "image_aspect": "landscape" if size[0] > size[1]
            else "portrait",
            "board_rotation_deg_est": 0, "near_edge": "unknown",
            "tray_side": "both", "orientation_confidence": "medium",
            "notes": "overhead broadcast, fixed camera"}

# Africa sign correction: replacement rows for qmzJObOuKb4.
canon_labels = [json.loads(l) for l in open(CANON_LABELS)]
patch = []
for r in canon_labels:
    if r.get("source_id") == "qmzJObOuKb4" and r.get("status") == "labeled":
        nr = dict(r)
        nr["positive_color"] = "green"
        nr["negative_color"] = "orange"
        nr["points"] = [-p for p in r["points"]]
        nr["bar"] = {"positive": r["bar"]["negative"],
                     "negative": r["bar"]["positive"]}
        nr["borne_off"] = {"positive": r["borne_off"]["negative"],
                           "negative": r["borne_off"]["positive"]}
        nr["positive_is_lighter"] = True
        nr["sign_correction_iter10"] = {
            "action": "replace",
            "reason": "iter9 orange positive with positive_is_lighter "
                      "true was wrong; hue segmentation inside the "
                      "labeled inner field on qmzJObOuKb4 7200s and "
                      "9000s and d6rmNTK5zH8 7200s and 10800s gives "
                      "green median Y709 158-168 vs orange 93-110, "
                      "green lighter by 58-66; points sign flipped "
                      "and colors swapped so positive is the "
                      "lighter green set, matching d6rmNTK5zH8; "
                      "evidence in iter10-data/"
                      "africa-sign-evidence.json",
            "previous_positive_color": "orange"}
        nr["notes"] = ("sign corrected iter10: green is the higher "
                       "luminance set and is positive, orange "
                       "negative; " + r["notes"].replace(
                           "orange positive by luminance sample; ", "")
                       .replace("positive is the higher luminance "
                                "set; ", ""))
        patch.append(nr)
assert len(patch) == 2, len(patch)
for nr in patch:
    pos = sum(p for p in nr["points"] if p > 0) + nr["bar"]["positive"] \
        + nr["borne_off"]["positive"]
    neg = sum(-p for p in nr["points"] if p < 0) \
        + nr["bar"]["negative"] + nr["borne_off"]["negative"]
    assert (pos, neg) == (15, 15), (nr["timestamp_in_video_s"], pos, neg)

labels, manifest = [], []
for sid, s in SOURCES.items():
    manifest.append({"source_id": sid, "kind": "source",
                     "url": f"https://www.youtube.com/watch?v={sid}",
                     "title": s["title"], "channel": s["channel"],
                     "license": "unknown, local eval only",
                     "board_type": "broadcast",
                     "usability_notes": s["notes"],
                     "local_path": f"{DATA}/{sid}",
                     "duration_s": s["duration_s"]})
manifest.append({
    "source_id": "qmzJObOuKb4", "kind": "source_correction",
    "url": "https://www.youtube.com/watch?v=qmzJObOuKb4",
    "title": "GRAND FINAL Africa Open 2026",
    "channel": "South African Backgammon Association - SABGA",
    "license": "unknown, local eval only", "board_type": "broadcast",
    "usability_notes": "correction iter10: replace the iter9 source "
                       "notes sign claim; green translucent is the "
                       "higher luminance set (median Y709 158-159 "
                       "on the two labeled frames) and is labeled "
                       "positive after the iter10 patch, orange "
                       "translucent is negative (median Y709 "
                       "93-95); burgundy field with red and cream "
                       "points, clock in right tray, player insets "
                       "and analysis panel left not used for labels",
    "local_path": f"{DATA}/qmzJObOuKb4", "duration_s": 20104})
seen = set()
for sid, t, top, bottom, bp, bn, op, on, note in LABELED:
    assert len(top) == 12 and len(bottom) == 12
    points = list(reversed(bottom)) + top
    pos = sum(p for p in points if p > 0) + bp + op
    neg = sum(-p for p in points if p < 0) + bn + on
    assert (pos, neg) == (15, 15), (sid, t, pos, neg, points)
    path = f"{DATA}/{sid}/frame_{t:05d}s.jpg"
    assert os.path.exists(path), path
    size = list(Image.open(path).size)
    seen.add((sid, t))
    labels.append({
        "status": "labeled", "source_id": sid, "frame_path": path,
        "timestamp_in_video_s": t,
        "positive_color": SOURCES[sid]["pos"],
        "negative_color": SOURCES[sid]["neg"], "points": points,
        "bar": {"positive": bp, "negative": bn},
        "borne_off": {"positive": op, "negative": on},
        "borne_off_inferred": bool(op or on),
        "totals_check": {"positive": pos, "negative": neg},
        "board_corners_px": SOURCES[sid]["corners"],
        "tray_side": "both", "image_size_px": size, "iteration": 10,
        "board_orientation": orient(size),
        "positive_is_lighter": True,
        "notes": note + "; counted stack by stack from physical "
        "board only, digital inset and analysis panels not used; "
        "corners are inner playing field corners per source from "
        "gradient peaks, bar spine and rect center agreement, and "
        "canonical tick grid overlay, approximate within roughly 5 "
        "to 15 px; positive is the higher luminance set verified "
        "by luminance sampling; pristine held out iter10, not used "
        "for training, tuning, or selection, first evaluation "
        "reported separately"})
for sid, t, reason in QUAR:
    path = f"{DATA}/{sid}/frame_{t:05d}s.jpg"
    assert os.path.exists(path), path
    size = list(Image.open(path).size)
    seen.add((sid, t))
    labels.append({"status": "quarantined", "source_id": sid,
                   "frame_path": path, "timestamp_in_video_s": t,
                   "iteration": 10, "reason": reason,
                   "board_orientation": orient(size)})
for sid, t in sorted(seen):
    manifest.append({
        "source_id": sid, "kind": "frame",
        "url": f"https://www.youtube.com/watch?v={sid}&t={t}s",
        "timestamp_in_video_s": t,
        "license": "unknown, local eval only",
        "board_type": "broadcast",
        "usability_notes": "labeled" if any(
            r["source_id"] == sid
            and r["timestamp_in_video_s"] == t
            and r["status"] == "labeled" for r in labels)
        else "quarantined",
        "local_path": f"{DATA}/{sid}/frame_{t:05d}s.jpg"})
canon = [json.loads(l) for l in open(CANON_MANIFEST)]
canon_ids = {r["source_id"] for r in canon if r.get("source_id")}
assert not (set(SOURCES) & canon_ids), set(SOURCES) & canon_ids
with open(os.path.join(HERE, "labels-patch-proposed-iter10.jsonl"),
          "w") as f:
    for r in patch + labels:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
with open(os.path.join(HERE, "manifest-additions-iter10.jsonl"),
          "w") as f:
    for r in manifest:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
from collections import Counter
print("patch replacement rows", len(patch))
print("new labeled", sum(r["status"] == "labeled" for r in labels),
      Counter(r["source_id"] for r in labels
              if r["status"] == "labeled"))
print("new quarantined",
      sum(r["status"] == "quarantined" for r in labels),
      Counter(r["source_id"] for r in labels
              if r["status"] == "quarantined"))
print("manifest rows", len(manifest), "sources", len(SOURCES),
      "+1 correction")
