#!/usr/bin/env python3
"""Iteration 11 pristine sources: freeze labels, corners, sign evidence.

Labels were read stack by stack from the physical board only, using tick
grid crops in overlays/. Digital insets, clocks, score and pip counts were
not used. Positive is the higher luminance checker set in every source,
verified below by per-checker center disk samples (Rec709 Y) on the first
checker of every occupied point in every labeled frame. Uncertain frames
are quarantined, never guessed. Canonical files are not edited. Proposed
additions are written as separate files for coordinator merge. Downloaded
frames stay local under data/ and must never be committed.
"""
import json
import os
import statistics

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.expanduser("~/workspace/board-vision-sim-loop/data")
CANON_MANIFEST = os.path.expanduser(
    "~/workspace/goals/backgammon-mastermind-board-scanner/hidden_files/data-manifest.jsonl")

ORIENT = {
    "home_board_side": "unknown", "camera_tilt_deg_est": 5,
    "camera_tilt_source": "visual_estimate", "image_aspect": "landscape",
    "board_rotation_deg_est": 0, "near_edge": "unknown", "tray_side": "both",
    "orientation_confidence": "medium",
    "notes": "overhead broadcast, fixed camera",
}

# top: points 13..24 left to right. bottom: points 12..1 left to right.
# bar and borne: (positive, negative). borne_inferred flags remainder reads.
SOURCES = {
    "tFaiykSfdDc": dict(
        title="Day 3: 2026 Atlanta Classic Backgammon Championship - Main Event Finals",
        channel="U.S. Backgammon Federation - USBGF", duration_s=21275,
        pos="white", neg="orange", corners=[[188, 48], [1192, 48], [1192, 1042], [188, 1042]],
        appearance="black field, red and pale blue points, pale cyan white vs salmon orange checkers with silver rims, light blue frame and trays",
        labeled={
            3600: dict(top=[-5,0,0,0,3,0,5,0,0,0,0,-2], bottom=[5,0,0,0,-3,1,-5,0,0,0,0,1], bar=(0,0), borne=(0,0), inf=False),
            7200: dict(top=[-4,0,0,0,3,-1,4,2,0,0,0,-1], bottom=[3,-1,0,0,-3,0,-3,-2,0,0,0,2], bar=(1,0), borne=(0,0), inf=False),
            16200: dict(top=[-5,0,0,0,4,0,5,0,0,0,0,-2], bottom=[4,0,0,0,-3,0,-5,0,0,1,0,1], bar=(0,0), borne=(0,0), inf=False),
            19800: dict(top=[0,0,0,0,0,0,0,0,0,0,5,0], bottom=[0,0,0,0,0,0,-2,0,0,-2,-3,-5], bar=(0,0), borne=(10,3), inf=True),
        },
        quarantined={
            9000: "transition graphic, no board",
            10800: "hand occluding bottom left stacks",
            12600: "hand moving a checker at bottom, mid move",
            14400: "arm occluding top left and hand moving a checker at bottom left",
        }),
    "u5WTdp-ocs8": dict(
        title="2025 Cherry Blossom Backgammon CHAMPIONSHIP! FINALS [Day 5]",
        channel="U.S. Backgammon Federation - USBGF", duration_s=20631,
        pos="white", neg="red", corners=[[355, 130], [1160, 130], [1160, 935], [355, 935]],
        appearance="black field, green and yellow points, printed Gammon Stuff logos, white cream vs red marbled checkers",
        labeled={
            10800: dict(top=[2,0,0,-3,0,0,0,-3,-1,-2,-2,-2], bottom=[0,0,0,2,3,2,3,0,0,2,-2,1], bar=(0,0), borne=(0,0), inf=False),
            12600: dict(top=[2,0,-2,2,-2,1,-3,-1,-2,0,1,0], bottom=[-2,2,0,0,2,0,3,2,-2,-1,0,0], bar=(0,0), borne=(0,0), inf=False),
            14400: dict(top=[5,0,0,0,-3,0,-5,0,0,0,0,2], bottom=[-5,0,0,0,3,0,5,0,0,0,0,-2], bar=(0,0), borne=(0,0), inf=False),
            16200: dict(top=[1,0,-2,-2,-3,-2,-2,-1,0,0,0,1], bottom=[-1,4,3,2,-2,2,0,0,0,0,2,0], bar=(0,0), borne=(0,0), inf=False),
            19800: dict(top=[-2,-2,0,-3,2,-2,-3,0,0,0,0,0], bottom=[2,0,0,2,2,2,2,2,1,0,0,-2], bar=(0,1), borne=(0,0), inf=False),
        },
        quarantined={
            7200: "arm occluding top center and center right stacks",
            9000: "hand moving checkers at top right, mid move",
            18000: "hand moving a checker at top left, mid move",
        }),
    "lfNwFaHHJJA": dict(
        title="FINALS ALL EVENTS & ABT Open Division Main Rounds 7 - 9 | Boston Open Backgammon Tournament 2026",
        channel="Backgammon Galaxy", duration_s=32501,
        pos="white", neg="black", corners=[[640, 145], [1655, 145], [1655, 985], [640, 985]],
        appearance="black field, orange and teal green points, white vs dark grey black checkers",
        labeled={
            3600: dict(top=[0,-2,-2,-2,-2,-3,0,-1,0,0,0,0], bottom=[0,1,2,0,-2,4,2,3,0,3,0,-1], bar=(0,0), borne=(0,0), inf=False),
            10800: dict(top=[-2,-3,-2,-4,-2,2,0,0,0,0,0,3], bottom=[0,0,0,0,0,4,0,3,0,0,2,0], bar=(1,0), borne=(0,2), inf=True),
            14400: dict(top=[-1,0,0,-1,2,-3,-3,-3,0,0,0,0], bottom=[0,0,0,3,2,4,2,2,0,-2,0,-2], bar=(0,0), borne=(0,0), inf=False),
            21600: dict(top=[2,0,0,0,0,-5,0,-4,0,0,0,5], bottom=[0,2,0,0,-2,4,0,2,0,0,0,-4], bar=(0,0), borne=(0,0), inf=False),
        },
        quarantined={
            7200: "break room shot, no readable board",
            18000: "hand occluding top right stacks",
            25200: "hand occluding bottom right stack",
            28800: "hand moving a checker at top right, mid move",
        }),
    "VXyb8EFtPTQ": dict(
        title="FINAL VIP BONANZA | OASIS 2026",
        channel="Mochy Backgammon", duration_s=7090,
        pos="white", neg="burgundy", corners=[[695, 160], [1615, 160], [1615, 1015], [695, 1015]],
        appearance="cream field, rust and grey points, printed Hard Rock logos, white vs burgundy purple marbled checkers",
        labeled={
            600: dict(top=[2,0,0,-2,-2,-2,0,-3,0,0,0,3], bottom=[0,0,0,-3,2,3,0,3,0,2,0,-3], bar=(0,0), borne=(0,0), inf=False),
            1800: dict(top=[0,-2,0,-2,-2,-2,-2,-2,0,0,-1,3], bottom=[0,0,1,-2,2,4,2,2,0,0,1,0], bar=(0,0), borne=(0,0), inf=False),
            2400: dict(top=[-2,0,2,0,-1,-3,-2,-2,0,-2,0,2], bottom=[0,-1,2,0,2,2,3,2,0,0,0,-2], bar=(0,0), borne=(0,0), inf=False),
            3000: dict(top=[-3,-1,1,-3,0,-3,-2,-2,0,0,0,0], bottom=[2,2,2,2,4,0,0,0,0,0,2,0], bar=(0,1), borne=(0,0), inf=False),
            4200: dict(top=[-2,-2,-2,-2,-2,-3,0,0,0,0,0,2], bottom=[2,0,2,2,-2,3,2,2,0,0,0,0], bar=(0,0), borne=(0,0), inf=False),
        },
        quarantined={
            1200: "arm occluding left half and center stacks",
            3600: "break time overlay covering center of board",
            4800: "hand occluding bottom center stack",
            6000: "break time overlay covering center of board",
        }),
    "d9osKFbHtVA": dict(
        title="Merit Open 2026",
        channel="Mochy Backgammon", duration_s=11185,
        pos="red", neg="black", corners=[[640, 90], [1710, 90], [1710, 990], [640, 990]],
        appearance="cream field, blue and tan points, printed Merit Park logos, red vs black checkers with embossed logos",
        labeled={
            2700: dict(top=[1,0,0,-2,-2,-3,-4,0,-2,0,0,3], bottom=[0,0,0,0,0,3,2,2,-2,2,0,2], bar=(0,0), borne=(0,0), inf=False),
            3600: dict(top=[0,0,0,0,-3,-3,-2,-3,4,-3,2,-1], bottom=[0,0,0,0,0,0,0,1,2,3,2,1], bar=(0,0), borne=(0,0), inf=False),
            5400: dict(top=[0,0,0,0,-2,0,-3,-3,-2,-3,0,1], bottom=[0,0,0,0,0,2,4,3,-2,2,1,2], bar=(0,0), borne=(0,0), inf=False),
            6300: dict(top=[-2,0,0,0,-2,-1,-2,-3,-1,0,0,-2], bottom=[1,2,0,0,2,-1,2,3,2,2,0,-1], bar=(0,0), borne=(1,0), inf=True),
        },
        quarantined={
            900: "hand blur occluding bottom center stacks",
            1800: "arm occluding top left, loose checkers in center, mid move",
            4500: "break time overlay covering center of board",
            7200: "player interview shot, no board",
            9000: "room shot, no readable board",
        }),
}


def frame_path(sid, t):
    return os.path.join(DATA, sid, "frame_%05ds.jpg" % t)


def col_frac(i):
    # canonical centers 38+22i (i<6) and 188+22(i-6), field 24..312
    c = 38 + 22 * i if i < 6 else 188 + 22 * (i - 6)
    return (c - 24) / 288.0


def sign_evidence(sid, src):
    """Median Rec709 Y of center disks on first checker of each occupied point."""
    (x0, y0), (x1, _), (_, y1), _ = src["corners"]
    pos_y, neg_y, pos_rgb, neg_rgb = [], [], [], []
    per_frame = {}
    for t, lab in sorted(src["labeled"].items()):
        im = np.asarray(Image.open(frame_path(sid, t)).convert("RGB")).astype(float)
        fp, fn = [], []
        for side, vals in (("top", lab["top"]), ("bottom", lab["bottom"])):
            for i, v in enumerate(vals):
                if v == 0:
                    continue
                cx = x0 + col_frac(i) * (x1 - x0)
                # first checker center sits about 4.3 percent of field height
                # from the edge on these overhead boards
                cy = y0 + 0.043 * (y1 - y0) if side == "top" else y1 - 0.043 * (y1 - y0)
                r = 10
                disk = im[int(cy) - r:int(cy) + r + 1, int(cx) - r:int(cx) + r + 1]
                yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
                disk = disk[(xx * xx + yy * yy) <= r * r]
                med = np.median(disk, axis=0)
                y709 = float(0.2126 * med[0] + 0.7152 * med[1] + 0.0722 * med[2])
                if v > 0:
                    pos_y.append(y709); pos_rgb.append(med.tolist()); fp.append(round(y709, 1))
                else:
                    neg_y.append(y709); neg_rgb.append(med.tolist()); fn.append(round(y709, 1))
        per_frame[str(t)] = {"positive_y709": fp, "negative_y709": fn}
    def stats(ys, rgbs):
        return {
            "n_checkers_sampled": len(ys),
            "median_y709": round(statistics.median(ys), 2),
            "mean_y709": round(statistics.mean(ys), 2),
            "min_y709": round(min(ys), 2), "max_y709": round(max(ys), 2),
            "median_rgb": [round(float(np.median([c[k] for c in rgbs])), 1) for k in range(3)],
        }
    ev = {
        "source_id": sid, "positive_color": src["pos"], "negative_color": src["neg"],
        "method": "median RGB of radius 10px center disk on first checker of every occupied point in every labeled frame, Rec709 Y, specular rims and logos avoided by center sampling",
        "positive": stats(pos_y, pos_rgb), "negative": stats(neg_y, neg_rgb),
        "per_frame": per_frame,
    }
    ev["median_gap_y709"] = round(ev["positive"]["median_y709"] - ev["negative"]["median_y709"], 2)
    ev["positive_is_lighter"] = ev["median_gap_y709"] > 0
    assert ev["positive_is_lighter"], (sid, ev)
    return ev


def main():
    canon = set()
    with open(CANON_MANIFEST) as f:
        for line in f:
            if line.strip():
                canon.add(json.loads(line)["source_id"])
    for sid in SOURCES:
        assert sid not in canon, sid

    evidence = {}
    label_rows, manifest_rows = [], []
    for sid, src in SOURCES.items():
        ev = sign_evidence(sid, src)
        evidence[sid] = ev
        manifest_rows.append({
            "source_id": sid, "kind": "source",
            "url": "https://www.youtube.com/watch?v=" + sid,
            "title": src["title"], "channel": src["channel"],
            "license": "unknown, local eval only", "board_type": "broadcast",
            "usability_notes": (
                "new pristine source iter11, overhead physical board, " + src["appearance"]
                + ", %s is the higher luminance set by per-checker center sample "
                  "(median Y709 %.1f, n=%d, vs %s %.1f, n=%d), labels from physical "
                  "board only, insets clocks and analysis not used, held out, "
                  "training workers must not use this source"
                % (src["pos"], ev["positive"]["median_y709"], ev["positive"]["n_checkers_sampled"],
                   src["neg"], ev["negative"]["median_y709"], ev["negative"]["n_checkers_sampled"])),
            "local_path": os.path.join(DATA, sid), "duration_s": src["duration_s"],
        })
        for t, lab in sorted(src["labeled"].items()):
            path = frame_path(sid, t)
            assert os.path.exists(path), path
            points = list(reversed(lab["bottom"])) + list(lab["top"])
            pos_total = sum(v for v in points if v > 0) + lab["bar"][0] + lab["borne"][0]
            neg_total = sum(-v for v in points if v < 0) + lab["bar"][1] + lab["borne"][1]
            assert (pos_total, neg_total) == (15, 15), (sid, t, pos_total, neg_total)
            label_rows.append({
                "status": "labeled", "source_id": sid, "frame_path": path,
                "timestamp_in_video_s": t, "positive_color": src["pos"],
                "negative_color": src["neg"], "points": points,
                "bar": {"positive": lab["bar"][0], "negative": lab["bar"][1]},
                "borne_off": {"positive": lab["borne"][0], "negative": lab["borne"][1]},
                "borne_off_inferred": lab["inf"],
                "totals_check": {"positive": 15, "negative": 15},
                "board_corners_px": src["corners"], "tray_side": "both",
                "image_size_px": [1920, 1080], "iteration": 11,
                "board_orientation": ORIENT,
                "notes": "iter11 pristine held out, manual inner field corners from tick grid overlay, positive is higher luminance set, sign evidence in sign-evidence-iter11.json, training workers must not use",
                "positive_is_lighter": True,
            })
            manifest_rows.append({
                "source_id": sid, "kind": "frame",
                "url": "https://www.youtube.com/watch?v=%s&t=%ds" % (sid, t),
                "timestamp_in_video_s": t, "license": "unknown, local eval only",
                "board_type": "broadcast", "usability_notes": "labeled",
                "local_path": path,
            })
        for t, reason in sorted(src["quarantined"].items()):
            path = frame_path(sid, t)
            assert os.path.exists(path), path
            label_rows.append({
                "status": "quarantined", "source_id": sid, "frame_path": path,
                "timestamp_in_video_s": t, "iteration": 11, "reason": reason,
                "board_orientation": ORIENT,
            })
            manifest_rows.append({
                "source_id": sid, "kind": "frame",
                "url": "https://www.youtube.com/watch?v=%s&t=%ds" % (sid, t),
                "timestamp_in_video_s": t, "license": "unknown, local eval only",
                "board_type": "broadcast", "usability_notes": "quarantined",
                "local_path": path,
            })

    with open(os.path.join(HERE, "labels-additions-iter11.jsonl"), "w") as f:
        for r in label_rows:
            f.write(json.dumps(r) + "\n")
    with open(os.path.join(HERE, "manifest-additions-iter11.jsonl"), "w") as f:
        for r in manifest_rows:
            f.write(json.dumps(r) + "\n")
    with open(os.path.join(HERE, "sign-evidence-iter11.json"), "w") as f:
        json.dump({
            "iteration": 11,
            "convention": "positive_is_lighter, positive is the higher luminance checker set",
            "sources": evidence,
        }, f, indent=2)
    lab = sum(1 for r in label_rows if r["status"] == "labeled")
    quar = sum(1 for r in label_rows if r["status"] == "quarantined")
    print("labeled", lab, "quarantined", quar, "sources", len(SOURCES))
    for sid, ev in evidence.items():
        print(sid, ev["positive_color"], ev["positive"]["median_y709"],
              "vs", ev["negative_color"], ev["negative"]["median_y709"],
              "gap", ev["median_gap_y709"])


if __name__ == "__main__":
    main()
