#!/usr/bin/env python3
"""Manual corner refits, iteration 6.

Convention: inner playing field rectangle, TL TR BR BL in original
image pixels, the quad that eval_real warps onto field rect
(24, 20) to (312, 250). Edges sit at the base of the outer points,
roughly tangent to outer and top or bottom checkers, excluding rail,
tray, and overlay panels. This is one consistent convention for all
sources, replacing the mixed field, rail, and tray conventions in the
existing row corners and per-source fallbacks.

Method: one representative labeled frame per source and resolution
directory was viewed with the old manual or fallback rectangle and
the auto rectangle overlaid, coordinates were read off the playing
surface edges, then a verification overlay with the refit rectangle,
the 12 canonical point-center ticks, and the bar center line was
viewed and checked for tick alignment with point triangles and
checker columns. Broadcast cameras are fixed within a source and
resolution, so one rectangle applies to every labeled row in that
group; Wikimedia rows are individual photos and get individual
rectangles. Estimated accuracy is about 5 to 15 original px per edge,
worse where the field edge is cropped by the frame or occluded.

These rectangles were estimated by visual inspection. They were not
fit to downstream model output. Auto corners were visible in the
first overlay pass, so they are not fully independent of the auto
detector; the verification pass used only the refit and point ticks.
No em dashes.
"""

# (source_id, frame directory) -> (x0, y0, x1, y1)
REFITS = {
    ("PPu38oxZNaE", "PPu38oxZNaE"): (255, 50, 855, 662),
    ("cKO7bBCb7II", "cKO7bBCb7II"): (305, 38, 1048, 668),
    ("rACn3XKLOMM", "rACn3XKLOMM"): (363, 48, 1042, 665),
    ("6KkgZf582ro", "6KkgZf582ro"): (292, 18, 958, 705),
    ("a-NjHUOIo8w", "a-NjHUOIo8w"): (528, 62, 1090, 650),
    ("41aNoSehfZw", "41aNoSehfZw"): (435, 78, 1120, 672),
    ("Ow_-WNcpLKo", "Ow_-WNcpLKo"): (232, 128, 758, 598),
    ("41aNoSehfZw", "41aNoSehfZw-1080p"): (650, 118, 1685, 1010),
    ("PPu38oxZNaE", "PPu38oxZNaE-1080p"): (370, 70, 1282, 1008),
    ("Ow_-WNcpLKo", "Ow_-WNcpLKo-1080p"): (345, 190, 1138, 898),
    ("a-NjHUOIo8w", "a-NjHUOIo8w-1080p"): (795, 98, 1635, 978),
    ("d6rmNTK5zH8", "d6rmNTK5zH8-1080p"): (682, 62, 1670, 1002),
    ("b8Ncyz-tht0", "b8Ncyz-tht0-1080p"): (322, 205, 1100, 922),
    ("cKO7bBCb7II", "cKO7bBCb7II-1080p"): (458, 42, 1562, 1002),
    ("rACn3XKLOMM", "rACn3XKLOMM-1080p"): (540, 82, 1555, 995),
    ("6KkgZf582ro", "6KkgZf582ro-1080p"): (435, 28, 1432, 1048),
    ("DZvi938AG-k", "DZvi938AG-k-1080p"): (172, 142, 1098, 898),
    ("7KmvYPa0kus", "7KmvYPa0kus"): (208, 58, 1105, 982),
    ("spW1KHxS2lU", "spW1KHxS2lU"): (398, 118, 958, 642),
    ("5iOq4qCi-mM", "5iOq4qCi-mM"): (342, 198, 1162, 908),
}

WIKI_REFITS = {
    "Tavli_Board_with_slots_jpg.jpg": (270, 100, 1005, 800),
    "Tavli_Board_without_slots_traditional_1960s_jpg.jpg": (200, 132, 1055, 968),
}

# Per-group confidence in the rectangle, judged from edge visibility
# in the verification overlay. High: all four field edges clearly
# visible. Medium: an edge is cropped, occluded, or low contrast.
CONFIDENCE = {
    ("PPu38oxZNaE", "PPu38oxZNaE"): "high",
    ("cKO7bBCb7II", "cKO7bBCb7II"): "high",
    ("rACn3XKLOMM", "rACn3XKLOMM"): "high",
    ("6KkgZf582ro", "6KkgZf582ro"): "medium, top edge near frame top",
    ("a-NjHUOIo8w", "a-NjHUOIo8w"): "high",
    ("41aNoSehfZw", "41aNoSehfZw"): "high",
    ("Ow_-WNcpLKo", "Ow_-WNcpLKo"): "high",
    ("41aNoSehfZw", "41aNoSehfZw-1080p"): "high",
    ("PPu38oxZNaE", "PPu38oxZNaE-1080p"): "high",
    ("Ow_-WNcpLKo", "Ow_-WNcpLKo-1080p"): "high",
    ("a-NjHUOIo8w", "a-NjHUOIo8w-1080p"): "high",
    ("d6rmNTK5zH8", "d6rmNTK5zH8-1080p"): "high",
    ("b8Ncyz-tht0", "b8Ncyz-tht0-1080p"): "medium, left edge low contrast",
    ("cKO7bBCb7II", "cKO7bBCb7II-1080p"): "high",
    ("rACn3XKLOMM", "rACn3XKLOMM-1080p"): "high",
    ("6KkgZf582ro", "6KkgZf582ro-1080p"): "medium, top and bottom near frame edges",
    ("DZvi938AG-k", "DZvi938AG-k-1080p"): "medium, hand occlusion at bottom",
    ("7KmvYPa0kus", "7KmvYPa0kus"): "high",
    ("spW1KHxS2lU", "spW1KHxS2lU"): "high",
    ("5iOq4qCi-mM", "5iOq4qCi-mM"): "high",
}


def refit_corners(row):
    """Refit corners TL TR BR BL for a labeled row, or None."""
    import os
    if row["source_id"] == "wikimedia-commons":
        rect = WIKI_REFITS.get(os.path.basename(row["frame_path"]))
    else:
        key = (row["source_id"],
               os.path.basename(os.path.dirname(row["frame_path"])))
        rect = REFITS.get(key)
    if rect is None:
        return None
    x0, y0, x1, y1 = rect
    return [(float(x0), float(y0)), (float(x1), float(y0)),
            (float(x1), float(y1)), (float(x0), float(y1))]


def refit_confidence(row):
    import os
    if row["source_id"] == "wikimedia-commons":
        return "high"
    key = (row["source_id"],
           os.path.basename(os.path.dirname(row["frame_path"])))
    return CONFIDENCE.get(key, "medium")
