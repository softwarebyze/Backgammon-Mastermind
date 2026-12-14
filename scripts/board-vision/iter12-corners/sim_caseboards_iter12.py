#!/usr/bin/env python3
"""Iter12 case-board detector simulation study. No em dashes.

Question: which handheld geometries break the frozen iter9
reranker plus iter10 catastrophic gate, and does the gate route
those failures to manual corners without accepting catastrophic
picks? The iter9 renderer already draws case boards (rails, slot
trays, hinge bar band, checker stacks) but its target quads only
cover portrait end-on, landscape side-on with rotation sigma
2.2 degrees, broadcast, and overhead. Real iter11 failures were
landscape end-on, diagonal (8/8 catastrophic), and small boards
in street scenes, none of which the renderer could produce.

This study wraps that renderer with new target quads:
landscape end-on, diagonal 25 and 45 degrees, small-in-frame
side-on, low-angle strong foreshortening, and a case tray plus
rim overlay variant (slot trays drawn beyond both short field
edges and a rim ring around the field, so field corners are
inside a larger case outline). Controls are the native portrait
end-on and landscape side-on modes. Seeds 1200000+ are disjoint
from iter9 train (300000), iter9 val (700000), and iter10 sim
(900000). No real frame is used and no threshold is tuned here:
gate thresholds are frozen from iter10.

New detector idea, tested on simulation first with a frozen
rule: multi-rotation reranker. Run the reranker on the image
rotated by -45, -25, 0, 25, 45 degrees (PIL rotate, expand),
map corners back, and select the rotation with the lowest
predicted_err_px. No margin or gate change. If simulation does
not show a clear gain on diagonal scenes, the idea is not taken
to real held-out frames. If it does, real evaluation uses the
same frozen rule and is reported per source, dev flagged.

Frames are synthetic and written to /tmp only. Corner error is
mean per-corner px, minimized over perimeter rotations for
diagonal scenes, matching iter11. Catastrophic is over 100 px
at sim scale (704 px wide landscape, 384 px portrait; real
iter11 frames were mostly 1280 px, so px errors are not
directly comparable across the two, rates are the signal).
"""
import json
import math
import os
import sys
import tempfile
from multiprocessing import Pool

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "iter9-corners"))
sys.path.insert(0, os.path.join(ROOT, "iter10-corners"))
sys.path.insert(0, os.path.join(ROOT, "iter6-corners"))

VARIANTS = ("portrait_endon", "landscape_sideon",
            "landscape_endon", "diagonal25", "diagonal45",
            "small_sideon", "lowangle_sideon",
            "sideon_case_trays_rim")
N_PER = int(os.environ.get("N_PER", "16"))
ROTATIONS = (-45, -25, 0, 25, 45)
MULTIROT_VARIANTS = ("landscape_sideon", "diagonal25",
                     "diagonal45", "landscape_endon")
MULTIROT_N = int(os.environ.get("MULTIROT_N", "8"))


def rotate_quad(quad, cx, cy, deg):
    t = math.radians(deg)
    return [(cx + (x - cx) * math.cos(t) - (y - cy) * math.sin(t),
             cy + (x - cx) * math.sin(t) + (y - cy) * math.cos(t))
            for x, y in quad]


def sideon_quad(rng, W, H, width_frac, far_ratio, height_frac,
                cx_frac=0.5, cy_frac=0.52):
    near_w = width_frac * W
    far_w = near_w * far_ratio
    field_h = near_w * 0.8 * height_frac
    cx = cx_frac * W + rng.normal(0, 0.02 * W)
    cy = cy_frac * H + rng.normal(0, 0.02 * H)
    skew = rng.normal(0, 0.015 * W)
    top, bot = cy - field_h / 2, cy + field_h / 2
    return [(cx - far_w / 2 + skew, top),
            (cx + far_w / 2 + skew, top + rng.normal(0, 0.006 * H)),
            (cx + near_w / 2, bot + rng.normal(0, 0.006 * H)),
            (cx - near_w / 2, bot)]


def make_target_quad(variant, params):
    """Return a target_quad(rng, mode, W, H) for the renderer."""
    def tq(rng, mode, W, H):
        if variant == "landscape_endon":
            # Camera at the short end, landscape photo: near short
            # edge wide at bottom, long axis receding vertically.
            near_w = rng.uniform(0.42, 0.72) * W
            far_w = near_w * rng.uniform(0.55, 0.85)
            field_h = near_w * 1.25 * rng.uniform(0.45, 0.8)
            field_h = min(field_h, 0.92 * H)
            cx = W / 2 + rng.normal(0, 0.04 * W)
            bot = rng.uniform(0.82, 0.98) * H
            top = bot - field_h
            skew = rng.normal(0, 0.015 * W)
            # Canonical TL TR BR BL, TL at bottom-left as in the
            # portrait end-on convention.
            quad = [(cx - near_w / 2, bot),
                    (cx - far_w / 2 + skew, top),
                    (cx + far_w / 2 + skew, top),
                    (cx + near_w / 2, bot)]
            params.update(rotation_deg=0.0,
                          far_near_ratio=round(far_w / near_w, 3))
        elif variant in ("diagonal25", "diagonal45"):
            base = 25.0 if variant == "diagonal25" else 45.0
            deg = base * rng.choice([-1, 1]) + rng.normal(0, 3)
            # Shrink so the rotated quad mostly stays in frame.
            quad = sideon_quad(rng, W, H, rng.uniform(0.55, 0.72),
                               rng.uniform(0.8, 0.97),
                               rng.uniform(0.65, 0.95))
            quad = rotate_quad(quad, W / 2, H / 2, deg)
            params.update(rotation_deg=round(float(deg), 1))
        elif variant == "small_sideon":
            quad = sideon_quad(rng, W, H, rng.uniform(0.34, 0.52),
                               rng.uniform(0.8, 0.98),
                               rng.uniform(0.6, 1.0),
                               cx_frac=rng.uniform(0.35, 0.65),
                               cy_frac=rng.uniform(0.4, 0.62))
            params.update(rotation_deg=0.0)
        elif variant == "lowangle_sideon":
            quad = sideon_quad(rng, W, H, rng.uniform(0.7, 0.97),
                               rng.uniform(0.5, 0.75),
                               rng.uniform(0.35, 0.55))
            params.update(rotation_deg=0.0)
        else:  # sideon_case_trays_rim uses a plain side-on quad
            quad = sideon_quad(rng, W, H, rng.uniform(0.58, 0.8),
                               rng.uniform(0.82, 0.98),
                               rng.uniform(0.65, 0.95))
            params.update(rotation_deg=0.0)
        return [(float(x), float(y)) for x, y in quad]
    return tq


def add_case_trays_rim(arr, quad, rng):
    """Draw slot trays beyond both short edges and a rim ring.

    Field corners stay the label; the case outline is larger.
    This is the confusion a real case board presents and the
    base renderer only draws inside its board plane, where the
    tray extent is tied to its own rail randomization.
    """
    img = Image.fromarray(arr)
    d = ImageDraw.Draw(img, "RGBA")
    q = [np.array(p, float) for p in quad]
    # Long axis direction and short edge vectors.
    for a, b, sign in ((q[3], q[0], -1), (q[1], q[2], 1)):
        # Outward normal of the short edge, away from centroid.
        edge = b - a
        normal = np.array([-edge[1], edge[0]])
        normal = normal / (np.linalg.norm(normal) + 1e-9)
        centroid = np.mean(q, axis=0)
        if np.dot(normal, (a + b) / 2 - centroid) < 0:
            normal = -normal
        depth = rng.uniform(0.1, 0.18) * np.linalg.norm(q[1] - q[0])
        a2, b2 = a + normal * depth, b + normal * depth
        base = tuple(int(v) for v in rng.integers(40, 120, size=3))
        d.polygon([tuple(a), tuple(b), tuple(b2), tuple(a2)],
                  fill=base + (255,))
        for i in range(1, 6):  # slot dividers
            t = i / 6
            p1 = a + (b - a) * t
            p2 = a2 + (b2 - a2) * t
            d.line([tuple(p1), tuple(p2)],
                   fill=tuple(min(255, int(c * 1.5)) for c in base)
                   + (255,), width=3)
        # Checkers resting in the tray.
        for _ in range(int(rng.integers(0, 5))):
            t, s = rng.uniform(0.08, 0.92), rng.uniform(0.2, 0.8)
            c = a + (b - a) * t + normal * depth * s
            r = rng.uniform(10, 18)
            col = (235, 230, 220, 255) if rng.random() < 0.5 \
                else (35, 30, 28, 255)
            d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r],
                      fill=col)
    # Rim ring around the field.
    d.line([tuple(p) for p in quad] + [tuple(quad[0])],
           fill=(60, 42, 28, 255), width=int(rng.integers(8, 16)))
    return np.asarray(img)


def detect(path):
    """Frozen iter9 reranker, unique temp file for portrait."""
    import corner_detect_v5 as C
    from candidate_features import candidate_features, propose_rects
    from train_reranker import MLP, augment
    model, mean, std = MLP.load(os.path.join(
        ROOT, "iter9-corners", "model_reranker_iter9.npz"))
    im = Image.open(path).convert("RGB")
    W, H = im.size
    tmp = None
    if W < H:
        fd, tmp = tempfile.mkstemp(suffix=".jpg")
        os.close(fd)
        im.transpose(Image.ROTATE_270).save(tmp, quality=95)
        frame = C._Frame(tmp)

        def back(quad):
            return [(float(y), float(H - 1 - x)) for x, y in quad]
    else:
        frame = C._Frame(path)

        def back(quad):
            return [(float(x), float(y)) for x, y in quad]
    try:
        rects = propose_rects(frame)
        feats = np.stack([candidate_features(frame, r)
                          for r in rects])
        x = augment(feats, np.zeros(len(feats), dtype=int))
        x = ((x - mean) / std).astype(np.float32)
        pred = model.forward(x)
        order = np.argsort(pred)
        quads = []
        for rect in rects:
            l, t, r, b = [v / frame.scale for v in rect]
            quads.append(back([(l, t), (r, t), (r, b), (l, b)]))
        best = int(order[0])
        candidates = [
            {"corners": quads[i],
             "predicted_err_px": float(np.exp(pred[i]) - 5),
             "features": feats[i].tolist()} for i in order]
        return quads[best], candidates
    finally:
        if tmp and os.path.exists(tmp):
            os.remove(tmp)


def corner_err(corners, ref):
    c = np.array(corners, float)
    r = np.array(ref, float)
    return float(min(
        np.sqrt(((c - np.roll(r, k, axis=0)) ** 2).sum(1)).mean()
        for k in range(4)))


def quad_area(q):
    q = np.array(q, float)
    return float(0.5 * abs(np.dot(q[:, 0], np.roll(q[:, 1], 1))
                           - np.dot(q[:, 1], np.roll(q[:, 0], 1))))


def long_axis_deg(q):
    q = np.array(q, float)
    edges = [q[(i + 1) % 4] - q[i] for i in range(4)]
    e = max(edges, key=lambda v: np.linalg.norm(v))
    return float(math.degrees(math.atan2(e[1], e[0])) % 180)


def rotate_image_points(points, size, new_size, deg):
    """Map points through PIL Image.rotate(deg, expand=True).

    Verified empirically against a marker pixel before use.
    """
    cx, cy = (size[0] - 1) / 2, (size[1] - 1) / 2
    ncx, ncy = (new_size[0] - 1) / 2, (new_size[1] - 1) / 2
    t = math.radians(deg)
    out = []
    for x, y in points:
        dx, dy = x - cx, y - cy
        out.append((ncx + dx * math.cos(t) + dy * math.sin(t),
                    ncy - dx * math.sin(t) + dy * math.cos(t)))
    return out


def multirot_detect(path):
    """Frozen rule: lowest predicted_err_px over rotations."""
    im = Image.open(path).convert("RGB")
    results = []
    for deg in ROTATIONS:
        if deg == 0:
            pick, cands = detect(path)
            results.append(dict(deg=0, corners=pick,
                                predicted_err_px=round(
                                    cands[0]["predicted_err_px"], 1)))
            continue
        rot = im.rotate(deg, expand=True,
                        fillcolor=(90, 90, 90))
        fd, tmp = tempfile.mkstemp(suffix=".jpg")
        os.close(fd)
        try:
            rot.save(tmp, quality=92)
            pick, cands = detect(tmp)
        finally:
            os.remove(tmp)
        back = rotate_image_points(pick, rot.size, im.size, -deg)
        results.append(dict(deg=deg, corners=back,
                            predicted_err_px=round(
                                cands[0]["predicted_err_px"], 1)))
    chosen = min(results, key=lambda r: r["predicted_err_px"])
    return chosen, results


def one(args):
    variant, idx = args
    import sim_corners
    from gate import gate_features, gate_tier
    seed = 1200000 + VARIANTS.index(variant) * 10000 + idx
    rng = np.random.default_rng(seed)
    params = {}
    if variant in ("portrait_endon", "landscape_sideon"):
        arr, quad, _m, (W, H) = sim_corners.render_scene(
            rng, mode=variant)
        params.update(rotation_deg=None)
    else:
        orig = sim_corners.target_quad
        sim_corners.target_quad = make_target_quad(variant, params)
        try:
            arr, quad, _m, (W, H) = sim_corners.render_scene(
                rng, mode="landscape_sideon")
        finally:
            sim_corners.target_quad = orig
    if variant == "sideon_case_trays_rim":
        arr = add_case_trays_rim(arr, quad, rng)
    fd, path = tempfile.mkstemp(suffix=".jpg")
    os.close(fd)
    try:
        Image.fromarray(arr).save(path, quality=92)
        pick, cands = detect(path)
        feats = gate_features(cands)
        rec = dict(
            variant=variant, seed=seed, size=[W, H],
            params=params,
            err_px=round(corner_err(pick, quad), 1),
            oracle_rect_err_px=round(corner_err(
                [(min(x for x, y in quad), min(y for x, y in quad)),
                 (max(x for x, y in quad), min(y for x, y in quad)),
                 (max(x for x, y in quad), max(y for x, y in quad)),
                 (min(x for x, y in quad), max(y for x, y in quad))],
                quad), 1),
            area_ratio=round(quad_area(pick)
                             / max(quad_area(quad), 1), 3),
            center_offset_frac=round(float(np.linalg.norm(
                np.mean(pick, axis=0) - np.mean(quad, axis=0)))
                / max(W, H), 3),
            axis_deg_err=round(abs(
                (long_axis_deg(pick) - long_axis_deg(quad) + 90)
                % 180 - 90), 1),
            board_bbox_frac=round(
                (max(x for x, y in quad) - min(x for x, y in quad))
                * (max(y for x, y in quad)
                   - min(y for x, y in quad)) / (W * H), 3),
            gate_tier=gate_tier(feats), gate_feats=feats,
            pick=[[round(float(x), 1), round(float(y), 1)]
                  for x, y in pick],
            truth=[[round(float(x), 1), round(float(y), 1)]
                   for x, y in quad])
        if variant in MULTIROT_VARIANTS and idx < MULTIROT_N:
            chosen, all_rot = multirot_detect(path)
            rec["multirot"] = dict(
                chosen_deg=chosen["deg"],
                err_px=round(corner_err(chosen["corners"], quad), 1),
                oracle_best_err_px=round(min(
                    corner_err(r["corners"], quad)
                    for r in all_rot), 1),
                per_deg=[dict(deg=r["deg"],
                              err_px=round(corner_err(
                                  r["corners"], quad), 1),
                              predicted_err_px=r["predicted_err_px"])
                         for r in all_rot])
        return rec
    finally:
        os.remove(path)


def agg(recs):
    e = np.array([r["err_px"] for r in recs], float)
    tiers = {t: sum(1 for r in recs if r["gate_tier"] == t)
             for t in ("accept", "warn", "decline")}
    cat = [r for r in recs if r["err_px"] > 100]
    good = [r for r in recs if r["err_px"] < 50]
    return dict(
        n=len(recs),
        mean_px=round(float(e.mean()), 1),
        median_px=round(float(np.median(e)), 1),
        p90_px=round(float(np.percentile(e, 90)), 1),
        within_50px=int((e < 50).sum()),
        catastrophic_gt100=int((e > 100).sum()),
        oracle_rect_mean_px=round(float(np.mean(
            [r["oracle_rect_err_px"] for r in recs])), 1),
        gate_tiers=tiers,
        catastrophic_accepted=sum(
            1 for r in cat if r["gate_tier"] == "accept"),
        catastrophic_warned=sum(
            1 for r in cat if r["gate_tier"] == "warn"),
        catastrophic_declined=sum(
            1 for r in cat if r["gate_tier"] == "decline"),
        good_declined=sum(1 for r in good
                          if r["gate_tier"] == "decline"),
        good_n=len(good),
        median_margin_px=round(float(np.median(
            [r["gate_feats"]["margin_px"] for r in recs])), 1),
        median_predicted_err_px=round(float(np.median(
            [r["gate_feats"]["predicted_err_px"] for r in recs])), 1),
        median_area_ratio=round(float(np.median(
            [r["area_ratio"] for r in recs])), 3),
        median_axis_deg_err=round(float(np.median(
            [r["axis_deg_err"] for r in recs])), 1),
        median_center_offset_frac=round(float(np.median(
            [r["center_offset_frac"] for r in recs])), 3))


def main():
    jobs = [(v, i) for v in VARIANTS for i in range(N_PER)]
    with Pool(3) as pool:
        recs = pool.map(one, jobs, chunksize=2)
    summary = {v: agg([r for r in recs if r["variant"] == v])
               for v in VARIANTS}
    summary["all"] = agg(recs)
    mr = {}
    for v in MULTIROT_VARIANTS:
        sel = [r for r in recs if r["variant"] == v
               and "multirot" in r]
        if not sel:
            continue
        base = np.array([r["err_px"] for r in sel], float)
        chosen = np.array([r["multirot"]["err_px"] for r in sel],
                          float)
        oracle = np.array([r["multirot"]["oracle_best_err_px"]
                           for r in sel], float)
        mr[v] = dict(
            n=len(sel),
            base_mean_px=round(float(base.mean()), 1),
            base_catastrophic=int((base > 100).sum()),
            multirot_mean_px=round(float(chosen.mean()), 1),
            multirot_median_px=round(float(np.median(chosen)), 1),
            multirot_catastrophic=int((chosen > 100).sum()),
            multirot_within_50px=int((chosen < 50).sum()),
            oracle_rotation_mean_px=round(float(oracle.mean()), 1),
            chosen_deg_counts={str(d): sum(
                1 for r in sel if r["multirot"]["chosen_deg"] == d)
                for d in ROTATIONS})
    out = dict(
        definition="synthetic case-board scenes, iter9 renderer "
                   "with iter12 target quads and tray/rim overlay; "
                   "seeds 1200000+ disjoint from train/val/iter10 "
                   "sim; frozen iter9 reranker and iter10 gate, "
                   "no threshold tuning; catastrophic over 100 px "
                   "at sim scale; multi-rotation rule frozen as "
                   "lowest predicted_err_px over -45,-25,0,25,45",
        n_per_variant=N_PER, summary=summary, multirot=mr)
    json.dump(out, open(os.path.join(
        HERE, "metrics-sim-caseboards-iter12.json"), "w"), indent=1)
    with open(os.path.join(
            HERE, "per-scene-sim-caseboards-iter12.jsonl"), "w") as f:
        for r in recs:
            f.write(json.dumps(r) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
