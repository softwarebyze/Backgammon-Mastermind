#!/usr/bin/env python3
"""Build iter10 corner set: iter9 n=10 plus 4 new corner-only
landscape tilted frames from existing local data, no downloads.

New frames were already local (Wikimedia photos downloaded in
earlier iterations and the Istanbul handheld video frames).
Corners are geometry-inspection estimates, approximate within
roughly 20 to 35 px, no position labels guessed. Corner order
matches iter9: board-intrinsic TL TR BR BL, u axis along the
12 points. For the landscape photos the far edge is the top
edge. Frames local only, never committed. No em dashes.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.expanduser("~/workspace/board-vision-sim-loop/data")

NEW = [
    dict(source_id="wikimedia-commons",
         frame="Backgammon_48176206642_jpg.jpg",
         image_size_px=[1280, 853],
         board_corners_px=[[545, 200], [1105, 260], [1005, 540],
                           [170, 380]],
         mode="landscape_sideon",
         provenance="existing local Wikimedia photo, quarantined "
                    "for position in earlier iterations, corners "
                    "by geometry inspection iter10, hand blur over "
                    "far half, field corners visible, approx "
                    "30 px"),
    dict(source_id="wikimedia-commons",
         frame="Backgammon_game_jpg.jpg",
         image_size_px=[1274, 859],
         board_corners_px=[[300, 250], [850, 315], [850, 760],
                           [30, 625]],
         mode="landscape_sideon",
         provenance="existing local Wikimedia photo, not "
                    "position-labeled, corners by geometry "
                    "inspection iter10, arm occludes board "
                    "middle, corners visible, approx 30 px"),
    dict(source_id="wikimedia-commons",
         frame="The_backgammon_board_19418977_jpg.jpg",
         image_size_px=[640, 480],
         board_corners_px=[[55, 95], [585, 90], [625, 425],
                           [15, 430]],
         mode="landscape_endon",
         provenance="existing local Wikimedia photo, not "
                    "position-labeled, corners by geometry "
                    "inspection iter10, end-on trapezoid, "
                    "approx 15 px"),
    dict(source_id="j7k3t_ns6Rk",
         frame="frame_00400s.jpg",
         image_size_px=[1920, 1080],
         board_corners_px=[[820, 745], [1245, 735], [1385, 965],
                           [800, 985]],
         mode="landscape_endon",
         provenance="existing local quarantined Istanbul "
                    "handheld frame, corner-quarantined in iter9 "
                    "as small, re-inspected iter10: board about "
                    "560 px wide, corners locatable approx 25 px, "
                    "hand near near-left corner"),
]

REJECTED = [
    dict(source_id="wikimedia-commons",
         frame="Backgammon_study_jpg.jpg",
         reason="closeup of die and checker, no full board"),
    dict(source_id="wikimedia-commons",
         frame="Double_or_Quits_54132075315_jpg.jpg",
         reason="closeup of dice and checkers, no full board"),
    dict(source_id="wikimedia-commons",
         frame="Greek_Coffee_next_to_a_board_of_Tavli_jpg.jpg",
         reason="half board cropped at top and left"),
    dict(source_id="wikimedia-commons",
         frame="Backgammon_4765038741_jpg.jpg",
         reason="half board closeup, cropped"),
    dict(source_id="wikimedia-commons",
         frame="Backgammon_Iran_jpg.jpg",
         reason="board cropped left and bottom"),
    dict(source_id="wikimedia-commons",
         frame="Backgammon_ace_deuce_7602781966_jpg.jpg",
         reason="board cropped on all sides"),
    dict(source_id="wikimedia-commons",
         frame="Backgammon_Players_Brighton_Beach_Brooklyn_2012_jpg.jpg",
         reason="far right corner occluded by player arm and body"),
    dict(source_id="wikimedia-commons",
         frame="Game_over_29383818486_jpg.jpg",
         reason="board cropped, corners outside frame"),
]


def main():
    rows = [json.loads(l) for l in open(os.path.join(
        HERE, "..", "iter9-corners", "corner-labels-iter9.jsonl"))]
    out = []
    for r in rows:
        r = dict(r)
        r["set"] = "iter9"
        out.append(r)
    for r in NEW:
        row = dict(r)
        row["frame_path"] = os.path.join(DATA, r["source_id"],
                                         r["frame"])
        row["corner_status"] = "corner_only_position_quarantined"
        row["set"] = "iter10_new"
        out.append(row)
    for r in REJECTED:
        out.append(dict(r, corner_status="corner_quarantined",
                        set="iter10_reviewed",
                        frame_path=os.path.join(DATA, r["source_id"],
                                                r["frame"])))
    with open(os.path.join(HERE, "corner-labels-iter10.jsonl"),
              "w") as f:
        for r in out:
            f.write(json.dumps(r) + "\n")
    labeled = [r for r in out
               if r["corner_status"] != "corner_quarantined"]
    print(f"corner-labeled {len(labeled)} "
          f"({sum(1 for r in labeled if r['set']=='iter9')} iter9 + "
          f"{sum(1 for r in labeled if r['set']=='iter10_new')} new), "
          f"quarantined {len(out)-len(labeled)}")


if __name__ == "__main__":
    main()
