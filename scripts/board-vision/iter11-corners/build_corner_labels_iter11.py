#!/usr/bin/env python3
"""Build iter11 corner labels and proposed label/manifest
additions. Labels were made by visual inspection with grid
overlays before any detector was run on the new frames.
Split by source was declared at label time: dev sources may be
used to explore quad or gate changes, heldout sources are
validation only. Frames local only, never committed.
Corner order is perimeter order starting at the canonical
top-left of the board as viewed, except diagonal boards where
it starts at the topmost corner and goes clockwise.
No em dashes.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
WIKI = os.path.join(HERE, "frames-local", "wikimedia-iter11")
PROV = json.load(open(os.path.join(WIKI, "provenance.json")))
LOCAL_WIKI = os.path.expanduser(
    "~/workspace/board-vision-sim-loop/data/wikimedia-commons")

START = [-2, 0, 0, 0, 0, 5, 0, 3, 0, 0, 0, -5,
         5, 0, 0, 0, -3, 0, -5, 0, 0, 0, 0, 2]

# source_id, file, corners, mode, split, position or None,
# positive, negative, note
ENTRIES = [
    ("wiki-026-4308596866", "026_Backgammon_4308596866_jpg.jpg",
     [[640, 115], [1200, 290], [775, 810], [45, 380]],
     "landscape_diagonal", "dev", None, None, None,
     "case board diagonal, hand at far corner, position "
     "quarantined, corners approx 40 px"),
    ("wiki-293614687", "Backgammon_293614687_jpg.jpg",
     [[300, 115], [1115, 155], [1145, 720], [165, 640]],
     "landscape_sideon", "heldout",
     [-4, 0, 0, 0, 5, 0, 5, 0, 0, -2, 0, 0,
      2, 0, 0, 0, 0, -5, 0, -4, 0, 0, 0, 3],
     "white", "brown",
     "all 30 checkers visible, totals 15/15, counted stack "
     "by stack, grid overlay verified"),
    ("wiki-psf", "Backgammon_PSF_jpg.jpg",
     [[455, 305], [800, 445], [430, 575], [165, 385]],
     "landscape_diagonal", "dev", None, None, None,
     "black and white diagonal board, position quarantined "
     "small stacks, corners approx 25 px"),
    ("wiki-001", "Backgammon_001_jpg.jpg",
     [[55, 15], [590, 15], [590, 465], [55, 465]],
     "landscape_sideon", "dev", START, "white", "black",
     "starting position, all 30 visible, mild tilt"),
    ("wiki-49543113023", "Backgammon_49543113023_jpg.jpg",
     [[105, 85], [1175, 95], [1185, 1145], [95, 1145]],
     "landscape_sideon", "dev",
     [-5, 0, 0, 0, 3, 0, 5, 0, 0, 0, 0, -2,
      2, 0, 0, 0, 0, -5, 0, -3, 0, 0, 0, 5],
     "light wood", "dark wood",
     "setup position as observed, nonstandard color "
     "placement, totals 15/15, dim photo"),
    ("wiki-board-jpg", "Backgammon_board_jpg.jpg",
     [[150, 90], [855, 90], [875, 680], [130, 680]],
     "landscape_sideon", "heldout", START, "white", "brown",
     "starting position, dice cups occlude two point tips "
     "but all stacks visible, totals 15/15"),
    ("wiki-deskohran-2009", "Deskohran_2009_353_jpg.jpg",
     [[530, 435], [825, 435], [950, 635], [545, 650]],
     "landscape_endon", "heldout", None, None, None,
     "end-on trapezoid, hand mid move, position quarantined"),
    ("wiki-etna-13",
     "Etna_festivalo_Ponto_de_Amikeco_2026_13_jpg.jpg",
     [[575, 255], [795, 255], [845, 435], [550, 435]],
     "landscape_endon", "dev", None, None, None,
     "end-on blue board, arms occlude field, position "
     "quarantined"),
    ("wiki-etna-14",
     "Etna_festivalo_Ponto_de_Amikeco_2026_14_jpg.jpg",
     [[575, 240], [800, 240], [850, 420], [555, 420]],
     "landscape_endon", "heldout", None, None, None,
     "end-on blue board, hand mid move, position quarantined"),
    ("wiki-tawleh-01", "Tawleh_Players_01_jpg.jpg",
     [[360, 380], [985, 380], [1180, 730], [45, 730]],
     "landscape_endon", "heldout", None, None, None,
     "strong trapezoid, blurred hand over field, tawleh "
     "counts quarantined"),
    ("wiki-pikiwiki-28934",
     "PikiWiki_Israel_28934_Cities_in_Israel_JPG.jpg",
     [[345, 520], [815, 515], [860, 705], [285, 710]],
     "landscape_endon", "heldout", None, None, None,
     "street board end-on, race position counts quarantined"),
    ("wiki-nardy-armenia", "Nardy_players_in_Armenia_jpg.jpg",
     [[575, 395], [790, 445], [650, 575], [395, 495]],
     "landscape_diagonal", "dev", None, None, None,
     "diagonal inlaid board, dim, position quarantined"),
    ("wiki-roy-zumberge",
     "Roy_F_Zumberge_with_Donald_G_Howdeshell_DPLA_"
     "956aef96633d2cd8c7008f0d997a963e_jpg.jpg",
     [[760, 550], [1180, 640], [960, 750], [490, 620]],
     "landscape_diagonal", "dev", None, None, None,
     "flat acey board on table diagonal, position quarantined"),
    ("wiki-17-10-17", "17_10_17_jpg.jpg",
     [[545, 545], [845, 620], [555, 745], [230, 640]],
     "landscape_diagonal", "heldout", None, None, None,
     "cafe board diagonal, few checkers visible, position "
     "quarantined"),
    ("wiki-48397852796", "48397852796_jpg.jpg",
     [[650, 460], [845, 615], [320, 695], [235, 525]],
     "landscape_diagonal", "dev", None, None, None,
     "black and white street board diagonal, hands over "
     "field, position quarantined"),
    ("wiki-backgammon12", "Backgammon12_jpg.jpg",
     [[450, 500], [770, 500], [855, 590], [375, 590]],
     "landscape_endon", "dev", None, None, None,
     "extreme end-on flat trapezoid, position quarantined"),
]

YT_ENTRIES = [
    # source_id, frame, corners, mode, split, title, channel,
    # duration_s, note
    ("NU7QtNOe4-g", "frame_00050s.jpg",
     [[70, 85], [545, 85], [625, 375], [15, 375]],
     "landscape_endon", "heldout",
     "Backgammon in the Park dudes", "The123clanger", 70,
     "park board end-on with glare, race counts quarantined"),
    ("sae_cNJI0hg", "frame_00020s.jpg",
     [[35, 465], [325, 465], [340, 590], [20, 590]],
     "portrait_endon", "dev",
     "Baba teaches you how to play Tavla (Backgammon)",
     "Serd Memz", 108,
     "portrait video, board small at bottom, position "
     "quarantined at this resolution"),
    ("ThnLywsTfLE", "frame_00180s.jpg",
     [[185, 215], [345, 270], [150, 405], [15, 300]],
     "portrait_diagonal", "heldout",
     "LIVE at Weekly Backgammon Tournament - HUGE Action "
     "[5/24/26]!", "Alex Eshaghian Backgammon", 442,
     "portrait handheld diagonal board, orange and cream "
     "checkers, blurry, position quarantined, corners "
     "approx 20 px"),
]

QUARANTINED = [
    ("wiki-392323481", "Backgammon_392323481_jpg.jpg",
     "board cropped at right and bottom, corners outside frame"),
    ("wiki-night-3468685282", "Backgammon_night_3468685282_jpg.jpg",
     "near board bottom corner occluded by beer mug"),
    ("wiki-saturday-afternoon",
     "Saturday_Afternoon_Backgammon_6784476822_jpg.jpg",
     "right and bottom corners occluded by player"),
    ("wiki-some-backgammon", "Some_backgammon_2382705999_jpg.jpg",
     "portrait photo, board cropped at right and bottom"),
    ("wiki-tawleh-02", "Tawleh_Players_02_jpg.jpg",
     "board cropped at left and bottom, arm over field"),
    ("wiki-tawleh-03", "Tawleh_Players_03_jpg.jpg",
     "board edge-on behind counter, field not visible"),
    ("wiki-48218966616", "Backgammon_48218966616_jpg.jpg",
     "board tiny and occluded by standing people"),
    ("wiki-nyc-union-square",
     "Nyc_union_square_backgammon_game_nov_2024_jpg.jpg",
     "board small in background, corners not reliably locatable"),
]


def main():
    from PIL import Image
    corner_rows = []
    label_rows = []
    manifest_rows = []
    for (sid, fname, corners, mode, split, points,
         pos, neg, note) in ENTRIES:
        path = os.path.join(WIKI, fname)
        prov = PROV.get(fname, {})
        size = list(Image.open(path).size)
        row = dict(source_id=sid, frame=fname, frame_path=path,
                   image_size_px=size, board_corners_px=corners,
                   mode=mode, split=split, set="iter11_new",
                   corner_status=("labeled_position_and_corners"
                                  if points else
                                  "corner_only_position_quarantined"),
                   provenance=(f"Wikimedia Commons {prov.get('title')} "
                               f"{prov.get('page')} license "
                               f"{prov.get('license')}, 1280px thumb "
                               f"downloaded iter11, local only"),
                   note=note)
        corner_rows.append(row)
        manifest_rows.append(dict(
            source_id=sid, kind="source", url=prov.get("page"),
            title=prov.get("title"), license=prov.get("license"),
            board_type="physical photo tilted/handheld",
            usability_notes=note, local_path=path))
        if points:
            assert sum(p for p in points if p > 0) == 15, sid
            assert sum(-p for p in points if p < 0) == 15, sid
            label_rows.append(dict(
                status="labeled", source_id=sid, frame_path=path,
                positive_color=pos, negative_color=neg,
                points=points,
                bar={"positive": 0, "negative": 0},
                borne_off={"positive": 0, "negative": 0},
                borne_off_inferred=False,
                totals_check={"positive": 15, "negative": 15},
                notes=note + f" | iter11 tilted/handheld, split "
                             f"{split}, corners approx 15 to 25 px",
                iteration=11, board_corners_px=corners,
                positive_is_lighter=True))
        else:
            label_rows.append(dict(
                status="quarantined", source_id=sid,
                frame_path=path, notes=note, iteration=11,
                board_corners_px=corners))
    # Existing local Wikimedia room photo, reviewed iter11.
    fname = "Backgammon_7433789872_jpg.jpg"
    path = os.path.join(LOCAL_WIKI, fname)
    row = dict(source_id="wiki-7433789872", frame=fname,
               frame_path=path,
               image_size_px=list(Image.open(path).size),
               board_corners_px=[[545, 515], [815, 490],
                                 [975, 635], [650, 690]],
               mode="landscape_diagonal", split="heldout",
               set="iter11_new",
               corner_status="corner_only_position_quarantined",
               provenance="existing local Wikimedia Commons photo, "
                          "reviewed iter11, corners by grid overlay",
               note="room board diagonal small in frame, position "
                    "quarantined, corners approx 20 px")
    corner_rows.append(row)
    label_rows.append(dict(status="quarantined",
                           source_id="wiki-7433789872",
                           frame_path=path, notes=row["note"],
                           iteration=11,
                           board_corners_px=row["board_corners_px"]))
    for (sid, frame, corners, mode, split, title, channel,
         dur, note) in YT_ENTRIES:
        path = os.path.join(HERE, "frames-local", sid, frame)
        t = int(frame[6:11])
        corner_rows.append(dict(
            source_id=sid, frame=frame, frame_path=path,
            image_size_px=list(Image.open(path).size),
            board_corners_px=corners, mode=mode, split=split,
            set="iter11_new",
            corner_status="corner_only_position_quarantined",
            provenance=(f"YouTube {title} by {channel}, "
                        f"https://www.youtube.com/watch?v={sid}"
                        f"&t={t}s, frame extracted iter11, "
                        f"license unknown, local eval only"),
            note=note))
        manifest_rows.append(dict(
            source_id=sid, kind="source",
            url=f"https://www.youtube.com/watch?v={sid}",
            title=title, channel=channel, duration_s=dur,
            license="unknown, local eval only",
            board_type="phone photo style video",
            usability_notes=note,
            local_path=os.path.dirname(path)))
        manifest_rows.append(dict(
            source_id=sid, kind="frame",
            url=f"https://www.youtube.com/watch?v={sid}&t={t}s",
            timestamp_in_video_s=t,
            license="unknown, local eval only",
            board_type="tilted/handheld",
            usability_notes="corner labeled, position quarantined",
            local_path=path))
        label_rows.append(dict(
            status="quarantined", source_id=sid, frame_path=path,
            timestamp_in_video_s=t, notes=note, iteration=11,
            board_corners_px=corners))
    for sid, fname, reason in QUARANTINED:
        path = os.path.join(WIKI, fname)
        prov = PROV.get(fname, {})
        corner_rows.append(dict(
            source_id=sid, frame=fname, frame_path=path,
            corner_status="corner_quarantined", reason=reason,
            set="iter11_reviewed",
            provenance=(f"Wikimedia Commons {prov.get('title')} "
                        f"{prov.get('page')} license "
                        f"{prov.get('license')}, reviewed iter11")))
    with open(os.path.join(HERE, "corner-labels-iter11.jsonl"),
              "w") as f:
        for r in corner_rows:
            f.write(json.dumps(r) + "\n")
    with open(os.path.join(
            HERE, "labels-additions-proposed-iter11.jsonl"),
            "w") as f:
        for r in label_rows:
            f.write(json.dumps(r) + "\n")
    with open(os.path.join(
            HERE, "manifest-additions-proposed-iter11.jsonl"),
            "w") as f:
        for r in manifest_rows:
            f.write(json.dumps(r) + "\n")
    labeled = [r for r in corner_rows
               if r["corner_status"] != "corner_quarantined"]
    print(f"corner labeled {len(labeled)}, position labeled "
          f"{sum(1 for r in label_rows if r['status']=='labeled')}, "
          f"quarantined reviewed {len(QUARANTINED)}")
    from collections import Counter
    print(Counter((r["split"], r["mode"]) for r in labeled))


if __name__ == "__main__":
    main()
