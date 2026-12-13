#!/usr/bin/env python3
"""Evaluate iteration 20 geometric gated ensembles (9 candidates).

Design fixed in iter20-coord/PREREGISTRATION-iter20.md before any candidate
evaluation. Selection ONLY held-out synthetic fresh seeds plus
expanded94 macro/LOSO; expanded94 is a development-set and every
expanded94 number here is a development-set number. Honest,
pristine, unseen, all221 never evaluated, tuned on, or used.
Bar head F2e2a275 frozen byte-equal, single bar head in every
ensemble, bar DP gamma 2.0, tau 0.55 decline gate, decline 0.6,
temperature 1.12 after combination. Gate definition, fixed
before scoring: per point or tray strip, p is the untempered
v14 top-class probability for that strip; the geometric
ensemble distribution replaces v14 only when p is below the
gate threshold (0.85 or 0.70), otherwise the untempered v14
distribution is kept unchanged. Bar strips never gated or
averaged. Mandatory review retained. Synthetic is not
real-photo accuracy. No em dashes.
"""
import argparse
import hashlib
import json
import os
import sys
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(HERE, "sim-prototype-v19"))
import prototype_v19 as P  # noqa: E402
import train_lib_v19 as T  # noqa: E402
import eval_lib_v19 as E  # noqa: E402
from inference_v19 import (PARAM_KEYS, POINT_PARAM_KEYS,  # noqa: E402
                           apply_temperature, extract_features,
                           forward as cnn_forward)

MEMBER_FILES = {
    "v14": "iter14-train/model_v14_candidateG36e1a10.npz",
    "D4": "iter19-train/model_v19_candidateD4.npz",
}
BAR_REFERENCE_FILE = "iter12-bar/model_bar_F2e2a275.npz"
# Fresh selection seeds, disjoint from iter19 training seeds
# (board seed0s 991000 to 994000) and iter19 selection seeds
# (board seed0s 1910900 to 1916900, theme seeds 946003 to 946106).
SELECTION_SEEDS = {
    "general_board_seed0": 2010900,
    "close_board_seed0_by_family_index": "2011900 + 1000 * i",
    "close_theme_seed": 2020003,
    "shadow_board_seed0": 2012900, "shadow_theme_seed": 2020102,
    "gibraltar_board_seed0": 2013900, "gibraltar_theme_seed": 2020103,
    "london_board_seed0": 2014900, "london_theme_seed": 2020104,
    "hard17_board_seed0": 2015900, "hard17_theme_seed": 2020105,
    "hard18_board_seed0": 2016900, "hard18_theme_seed": 2020106,
    "sizes_boards": {"general": 400, "close_per_family": 40,
                     "close_pooled": 240, "shadow": 160,
                     "gibraltar": 80, "london": 80,
                     "targeted_pooled": 320, "hard17": 160,
                     "hard18": 160, "hard_pooled": 320},
}
# name -> (D4 weight, gate threshold or None); geometric
# (weighted log-probability, renormalized) v14 plus D4, fixed in
# PREREGISTRATION-iter20.md. Gate: untempered v14 top-class
# probability per strip below threshold, stated before scoring.
CANDIDATES = {
    "G15": (0.15, None), "G25": (0.25, None), "G35": (0.35, None),
    "G15g85": (0.15, 0.85), "G25g85": (0.25, 0.85),
    "G35g85": (0.35, 0.85),
    "G15g70": (0.15, 0.70), "G25g70": (0.25, 0.70),
    "G35g70": (0.35, 0.70),
}
GATE_DEFINITION = ("per point or tray strip, p = untempered v14 "
                   "top-class probability for that strip; ensemble "
                   "replaces v14 only when p < gate threshold; "
                   "otherwise untempered v14 distribution kept; "
                   "bar strips never gated or averaged; "
                   "temperature 1.12 after combination")


def combine(d4_weight, gate, member_probs):
    """Geometric v14+D4 over point/tray strips, optional gate.

    member_probs: member -> array (..., 17) untempered. Gate uses
    untempered v14 top-class probability per strip (see header).
    """
    v14 = member_probs["v14"].astype(np.float64)
    if d4_weight == 0.0:
        return v14.astype(np.float32)
    d4 = member_probs["D4"].astype(np.float64)
    logp = ((1.0 - d4_weight) * np.log(np.maximum(v14, 1e-12))
            + d4_weight * np.log(np.maximum(d4, 1e-12)))
    logp = logp - logp.max(axis=-1, keepdims=True)
    e = np.exp(logp)
    geo = e / e.sum(axis=-1, keepdims=True)
    if gate is None:
        return geo.astype(np.float32)
    uncertain = v14.max(axis=-1, keepdims=True) < gate
    return np.where(uncertain, geo, v14).astype(np.float32)


def bar_hash(bar_params):
    h = hashlib.sha256()
    for k in PARAM_KEYS:
        h.update(k.encode())
        h.update(np.ascontiguousarray(bar_params[k]).tobytes())
    return h.hexdigest()


def load_members(smoke):
    members, bar_ref, meta = {}, None, {}
    for name, rel in MEMBER_FILES.items():
        path = os.path.join(ROOT, rel)
        with np.load(path) as z:
            keys = (POINT_PARAM_KEYS if "point_cw3b" in z.files
                    else PARAM_KEYS)
            point = {k: z["point_" + k].astype(np.float32) for k in keys}
            bar = {k: z["bar_" + k].astype(np.float32)
                   for k in PARAM_KEYS}
        if bar_ref is None:
            bar_ref = bar
        equal = all(np.array_equal(bar[k], bar_ref[k])
                    for k in PARAM_KEYS)
        assert equal, f"bar not byte-equal in {name}"
        members[name] = point
        with open(path, "rb") as fh:
            file_sha = hashlib.sha256(fh.read()).hexdigest()
        meta[name] = {
            "file": rel, "bytes": os.path.getsize(path),
            "file_sha256": file_sha,
            "point_params": int(sum(v.size for v in point.values())),
            "bar_byte_equal_F2e2a275": bool(equal),
            "bar_head_sha256_arrays": bar_hash(bar)}
        print(name, "point params", meta[name]["point_params"],
              "bytes", meta[name]["bytes"], "bar equal", equal,
              flush=True)
    # Verify against the standalone frozen bar reference file too.
    with np.load(os.path.join(ROOT, BAR_REFERENCE_FILE)) as z:
        ref = {k: z["bar_" + k].astype(np.float32)
               for k in PARAM_KEYS}
    per_array = {k: bool(np.array_equal(bar_ref[k], ref[k]))
                 for k in PARAM_KEYS}
    assert all(per_array.values()), per_array
    print("bar reference", BAR_REFERENCE_FILE,
          "per-array byte-equal", per_array,
          "hash", bar_hash(ref), flush=True)
    meta["_bar_reference"] = {
        "file": BAR_REFERENCE_FILE,
        "per_array_byte_equal": per_array,
        "bar_head_sha256_arrays": bar_hash(ref)}
    return members, bar_ref, meta


def render_selection(workers, scale):
    def n_boards(n):
        return max(10, int(round(n * scale)))
    P.sample_position = T.ORIG_SAMPLE_POSITION
    test_themes = (P.TEST_THEMES * 10 + P.REAL_BOARD_THEMES
                   + P.HARD_PAIR_THEMES + P.MALTA_OSLO_THEMES)
    sel = {}
    f, l, _ = P.gen_mix(
        n_boards(400), (("clean", "mild", 0.7), ("train", "mild", 0.3)),
        seed0=2010900, themes=test_themes, variants=("id", "auto_jitter"),
        workers=workers, label="iter20 synthetic general selection")
    sel["general"] = (f, l)
    close_themes = P.make_close_pair_themes(9, seed=2020003)
    sel["close"] = {}
    for i, fam in enumerate(P.CLOSE_PAIR_FAMILIES):
        f, l, _ = P.gen_mix(
            n_boards(40), (("clean", "mild", 0.7), ("train", "mild", 0.3)),
            seed0=2011900 + 1000 * i, themes=close_themes[fam],
            variants=("id", "auto_jitter"), workers=workers,
            label=f"iter20 synthetic close {fam}")
        sel["close"][fam] = (f, l)
    sel["targeted"] = {}
    f, l, _ = P.gen_mix(
        n_boards(160), (("dim", "shadow_mild", 0.5),
                        ("train", "shadow_mild", 0.3),
                        ("clean", "shadow_mild", 0.2)),
        seed0=2012900, themes=P.make_shadow_themes(32, seed=2020102),
        variants=("id", "auto_jitter"), workers=workers,
        label="iter20 synthetic shadow selection")
    sel["targeted"]["shadow"] = (f, l)
    f, l, _ = P.gen_mix(
        n_boards(80), (("clean", "mild", 0.6), ("train", "mild", 0.4)),
        seed0=2013900, themes=P.make_gibraltar_themes(16, seed=2020103),
        variants=("id", "auto_jitter"), workers=workers,
        label="iter20 synthetic gibraltar selection")
    sel["targeted"]["gibraltar"] = (f, l)
    f, l, _ = P.gen_mix(
        n_boards(80), (("tilt", "mild", 0.7),
                       ("tilt", "registration", 0.3)),
        seed0=2014900, themes=P.make_london_themes(16, seed=2020104),
        variants=("id", "auto_jitter"), workers=workers,
        label="iter20 synthetic london selection")
    sel["targeted"]["london"] = (f, l)
    sel["hard"] = {}
    f, l, _ = P.gen_mix(
        n_boards(160), (("clean", "mild", 0.5), ("train", "mild", 0.3),
                        ("dim", "shadow_mild", 0.2)),
        seed0=2015900, themes=P.make_hard17_themes(32, seed=2020105),
        variants=("id", "auto_jitter"), workers=workers,
        label="iter20 synthetic hard17 selection")
    sel["hard"]["hard17"] = (f, l)
    f, l, _ = P.gen_mix(
        n_boards(160), (("clean", "mild", 0.5), ("train", "mild", 0.3),
                        ("dim", "shadow_mild", 0.2)),
        seed0=2016900, themes=P.make_hard18_themes(32, seed=2020106),
        variants=("id", "auto_jitter"), workers=workers,
        label="iter20 synthetic hard18 selection")
    sel["hard"]["hard18"] = (f, l)
    return sel


def eval_from_probs(sel, probs):
    """probs: dict with general/close/targeted/hard probs arrays."""
    def pooled(sets, probs_by_set):
        feats = np.concatenate([f for f, _ in sets.values()])
        labels = np.concatenate([l for _, l in sets.values()])
        probs_all = np.concatenate(
            [probs_by_set[k] for k in sets], axis=0)
        return T.synthetic_point_eval(None, feats, labels, probs_all)
    return {
        "general": T.synthetic_point_eval(
            None, sel["general"][0], sel["general"][1],
            probs["general"]),
        "close_pooled": pooled(sel["close"], probs["close"]),
        "targeted_pooled": pooled(sel["targeted"], probs["targeted"]),
        "targeted_by_set": {
            nm: T.synthetic_point_eval(None, f, l, probs["targeted"][nm])
            for nm, (f, l) in sel["targeted"].items()},
        "hard17": T.synthetic_point_eval(
            None, sel["hard"]["hard17"][0], sel["hard"]["hard17"][1],
            probs["hard"]["hard17"]),
        "hard18": T.synthetic_point_eval(
            None, sel["hard"]["hard18"][0], sel["hard"]["hard18"][1],
            probs["hard"]["hard18"]),
        "hard_pooled": pooled(sel["hard"], probs["hard"]),
    }


def syn_conf_wrong(ev):
    total = 0
    for key in ("general", "close_pooled", "targeted_pooled",
                "hard17", "hard18"):
        for variant in ("id", "auto_jitter"):
            total += ev[key][variant]["confident_wrong"]
    return total


def expanded94_probs(members, bar_params):
    """Member untempered probs (28,17) per frame, auto and manual.

    Expanded94 only, development-set. Rows outside the expanded94
    source set are filtered out by eval_lib source set.
    """
    rows = [r for r in E.harness.load_labels(E.LABELS)
            if r["source_id"] in E.EXPANDED_SOURCES]
    assert len(rows) == 94, len(rows)
    auto = {}
    for name in ("iter6-combined/auto-corners-108.json",
                 "iter7-data/auto-corners-pristine-iter7.json"):
        auto.update(json.load(open(os.path.join(ROOT, name))))
    refit_raw = json.load(open(os.path.join(
        ROOT, "iter8-corners", "corners-refit-iter8.json")))
    refit = {k: v["board_corners_px_refit_iter8"]
             for k, v in refit_raw.items()
             if isinstance(v, dict) and "board_corners_px_refit_iter8" in v}
    manual = {E.key(r): refit.get(E.key(r), r["board_corners_px"])
              for r in rows}
    missing = [r for r in rows if E.key(r) not in auto]
    if missing:
        detector = E.load("corner_detect_v4", os.path.join(
            ROOT, "iter4-corners", "corner_detect_v4.py"))
        for r in missing:
            corners, score, info = detector.detect_corners(
                r["frame_path"], return_info=True)
            auto[E.key(r)] = [list(c) for c in corners]
            print("detected auto corners for", E.key(r), flush=True)
    out = {}
    pt_idx = list(range(24)) + [26, 27]
    for corner, cmap in (("manual", manual), ("auto", auto)):
        member_probs = {m: [] for m in members}
        bar_probs = []
        for row in rows:
            arr = E.harness.warp_frame(row["frame_path"],
                                       cmap[E.key(row)])
            feats = extract_features(arr)
            bar_probs.append(cnn_forward(
                bar_params, feats[24:26]).mean(axis=0))
            for m, point in members.items():
                probs = np.zeros((28, 17), dtype=np.float32)
                probs[pt_idx] = cnn_forward(point, feats[pt_idx])
                member_probs[m].append(probs)
        out[corner] = {
            "rows": rows,
            "member_probs": {m: np.stack(v)
                             for m, v in member_probs.items()},
            "bar_probs": np.stack(bar_probs)}
    return out


def expanded94_eval(exp, d4_weight, gate):
    results = {}
    for corner in ("auto", "manual"):
        data = exp[corner]
        combined = combine(d4_weight, gate, data["member_probs"])
        combined[:, 24, :] = data["bar_probs"]
        combined[:, 25, :] = data["bar_probs"]
        recs = []
        for i, row in enumerate(data["rows"]):
            sign = 1 if row.get("positive_is_lighter", True) else -1
            probs = E.harness.probs_to_label_space(
                apply_temperature(combined[i]), sign)
            dp, chosen = E.bar.decode_totals_dp_bar(
                probs, E.bar.CANDIDATE_CONFIG)
            raw, _ = E.harness.decode_raw(probs)
            recs.append(dict(source_id=row["source_id"],
                             frame=os.path.basename(row["frame_path"]),
                             pos_color=row["positive_color"],
                             neg_color=row["negative_color"],
                             truth=E.harness.label_strips(row), pred=dp,
                             raw=raw, chosen=chosen))
        m = E.stats(recs)
        m.update(E.macro_and_loso(recs))
        results[corner] = m
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--scale", type=float, default=1.0,
                    help="smoke only")
    args = ap.parse_args()
    smoke = args.scale != 1.0
    wall0 = time.time()
    members, bar_params, meta = load_members(smoke)
    frozen_hash = bar_hash(bar_params)
    print("frozen bar hash", frozen_hash, flush=True)

    t0 = time.time()
    sel = render_selection(args.workers, args.scale)
    render_s = time.time() - t0
    print(f"selection render {render_s:.0f}s", flush=True)

    # Member probs once per synthetic set; timing on general set.
    member_sel_probs, timing = {}, {}
    for m, point in members.items():
        t0 = time.time()
        gen_probs = T.probs_for(point, sel["general"][0])
        dt = time.time() - t0
        timing[m] = {"general_forward_seconds": dt,
                     "general_rows": int(len(sel["general"][1])),
                     "ms_per_board_row_24_strips":
                         1000.0 * dt / len(sel["general"][1])}
        member_sel_probs[m] = {
            "general": gen_probs,
            "close": {fam: T.probs_for(point, f)
                      for fam, (f, l) in sel["close"].items()},
            "targeted": {nm: T.probs_for(point, f)
                         for nm, (f, l) in sel["targeted"].items()},
            "hard": {nm: T.probs_for(point, f)
                     for nm, (f, l) in sel["hard"].items()}}
        print(m, "synthetic probs done",
              f"{timing[m]['ms_per_board_row_24_strips']:.1f} ms/row",
              flush=True)

    t0 = time.time()
    exp = expanded94_probs(members, bar_params)
    print(f"expanded94 member probs {time.time() - t0:.0f}s "
          f"(development-set)", flush=True)

    def candidate_probs(d4_weight, gate):
        mp = member_sel_probs
        return {
            "general": combine(d4_weight, gate,
                               {m: mp[m]["general"] for m in mp}),
            "close": {fam: combine(
                d4_weight, gate,
                {m: mp[m]["close"][fam] for m in mp})
                for fam in sel["close"]},
            "targeted": {nm: combine(
                d4_weight, gate,
                {m: mp[m]["targeted"][nm] for m in mp})
                for nm in sel["targeted"]},
            "hard": {nm: combine(
                d4_weight, gate,
                {m: mp[m]["hard"][nm] for m in mp})
                for nm in sel["hard"]}}

    rows = {}
    all_defs = dict(CANDIDATES)
    all_defs["v14"] = (0.0, None)
    for name, (d4_weight, gate) in all_defs.items():
        weights = ({"v14": 1.0} if name == "v14" else
                   {"v14": 1.0 - d4_weight, "D4": d4_weight})
        ev = eval_from_probs(sel, candidate_probs(d4_weight, gate))
        ex = expanded94_eval(exp, d4_weight, gate)
        ea, em = ex["auto"], ex["manual"]
        score = (0.25 * ea["macro_occupied_accuracy"]
                 + 0.15 * ea["macro_per_point"]
                 + 0.20 * ev["hard_pooled"]["auto_jitter"]
                 ["occupied_accuracy"]
                 + 0.15 * ev["targeted_by_set"]["shadow"]["auto_jitter"]
                 ["occupied_accuracy"]
                 + 0.10 * ev["general"]["auto_jitter"]["per_point_raw"]
                 + 0.15 * ev["close_pooled"]["auto_jitter"]
                 ["occupied_accuracy"])
        point_params = sum(meta[m]["point_params"] for m in weights)
        bar_params_n = int(sum(v.size for v in bar_params.values()))
        rows[name] = {
            "kind": "geometric_gated" if gate else "geometric",
            "d4_weight": d4_weight, "gate": gate,
            "gate_definition": GATE_DEFINITION if gate else None,
            "weights": weights, "score": score,
            "synthetic_confident_wrong_pooled": syn_conf_wrong(ev),
            "synthetic": ev,
            "expanded94_auto_development_set": ea,
            "expanded94_manual_development_set": em,
            "integration": {
                "models": sorted(weights),
                "point_params_total": point_params,
                "bar_params_shared": bar_params_n,
                "float16_bytes_estimate":
                    2 * (point_params + bar_params_n),
                "member_file_bytes_sum":
                    sum(meta[m]["bytes"] for m in weights),
                "forward_ms_per_board_row_estimate": sum(
                    timing[m]["ms_per_board_row_24_strips"]
                    for m in weights)}}
        print(name, "score", f"{score:.4f}",
              "exp auto", ea["exact"], "(development-set)",
              "exp manual", em["exact"], "(development-set)",
              "syn conf-wrong", rows[name]
              ["synthetic_confident_wrong_pooled"], flush=True)

    base = rows["v14"]
    bea, bem = (base["expanded94_auto_development_set"],
                base["expanded94_manual_development_set"])
    bev = base["synthetic"]
    for name, row in rows.items():
        ea, em = (row["expanded94_auto_development_set"],
                  row["expanded94_manual_development_set"])
        ev = row["synthetic"]
        gen = ev["general"]["auto_jitter"]
        bgen = bev["general"]["auto_jitter"]
        close = ev["close_pooled"]["auto_jitter"]
        bclose = bev["close_pooled"]["auto_jitter"]
        shadow = ev["targeted_by_set"]["shadow"]["auto_jitter"]
        bshadow = bev["targeted_by_set"]["shadow"]["auto_jitter"]
        targ = ev["targeted_pooled"]["auto_jitter"]
        btarg = bev["targeted_pooled"]["auto_jitter"]
        hard = ev["hard_pooled"]["auto_jitter"]
        bhard = bev["hard_pooled"]["auto_jitter"]
        guard = {
            "expanded_auto_exact_at_least_11_development_set":
                ea["exact_count"] >= 11,
            "expanded_manual_exact_at_least_10_development_set":
                em["exact_count"] >= 10,
            "decline_100_and_confident_wrong_0_expanded_development_set":
                ea["decline_rate"] == 1.0 and em["decline_rate"] == 1.0
                and ea["confident_wrong"] == 0
                and em["confident_wrong"] == 0,
            "synthetic_confident_wrong_pooled_at_most_baseline":
                row["synthetic_confident_wrong_pooled"]
                <= base["synthetic_confident_wrong_pooled"],
            "bar_head_frozen_byte_equal": True,
            "synthetic_general_jitter_pp_within_0.003":
                gen["per_point_raw"] >= bgen["per_point_raw"] - 0.003,
            "synthetic_shadow_jitter_occupied_within_0.005":
                shadow["occupied_accuracy"]
                >= bshadow["occupied_accuracy"] - 0.005,
            "synthetic_close_jitter_occupied_within_0.005":
                close["occupied_accuracy"]
                >= bclose["occupied_accuracy"] - 0.005,
            "synthetic_targeted_jitter_pp_within_0.003":
                targ["per_point_raw"] >= btarg["per_point_raw"] - 0.003,
            "synthetic_hard_pooled_jitter_occupied_within_0.002":
                hard["occupied_accuracy"]
                >= bhard["occupied_accuracy"] - 0.002,
            "synthetic_general_jitter_empty_within_0.005":
                gen["empty_accuracy"] >= bgen["empty_accuracy"] - 0.005,
            "synthetic_general_jitter_exact_at_least_baseline_minus_3":
                gen["raw_board_exact_count"]
                >= bgen["raw_board_exact_count"] - 3,
            "synthetic_close_jitter_exact_at_least_baseline_minus_2":
                close["raw_board_exact_count"]
                >= bclose["raw_board_exact_count"] - 2,
            "synthetic_shadow_jitter_exact_at_least_baseline_minus_2":
                shadow["raw_board_exact_count"]
                >= bshadow["raw_board_exact_count"] - 2,
            "synthetic_hard17_jitter_exact_at_least_baseline_minus_2":
                ev["hard17"]["auto_jitter"]["raw_board_exact_count"]
                >= bev["hard17"]["auto_jitter"]["raw_board_exact_count"] - 2,
            "synthetic_hard18_jitter_exact_at_least_baseline_minus_2":
                ev["hard18"]["auto_jitter"]["raw_board_exact_count"]
                >= bev["hard18"]["auto_jitter"]["raw_board_exact_count"] - 2,
            "macro_pp_and_occ_within_0.002_development_set":
                ea["macro_per_point"] >= bea["macro_per_point"] - 0.002
                and ea["macro_occupied_accuracy"]
                >= bea["macro_occupied_accuracy"] - 0.002,
            "expanded_auto_occupied_within_0.002_development_set":
                ea["occupied_accuracy"] >= bea["occupied_accuracy"] - 0.002,
            "expanded_auto_empty_at_least_90.6_development_set":
                ea["empty_accuracy"] >= 0.906,
        }
        row["guardrails"] = {k: bool(v) for k, v in guard.items()}
        row["guardrails_pass"] = bool(all(guard.values()))
        row["failed_guardrails"] = [k for k, v in guard.items() if not v]
        row["score_minus_v14"] = row["score"] - base["score"]
        row["adoptable_in_principle"] = bool(
            name != "v14" and row["guardrails_pass"]
            and row["score_minus_v14"] >= 0.0015)

    ranked = sorted(CANDIDATES, key=lambda n: rows[n]["score"],
                    reverse=True)
    eligible = [n for n in ranked if rows[n]["adoptable_in_principle"]]
    chosen = eligible[0] if eligible else None
    out = {
        "note": "Selection only on held-out synthetic fresh seeds plus "
                "expanded94 macro/LOSO; expanded94 is a "
                "development-set; honest, pristine, unseen, all221 "
                "never evaluated or used by this worker; mandatory "
                "review, decline 0.6, bar DP gamma 2.0, tau 0.55, "
                "bar head F2e2a275 frozen byte-equal, single bar "
                "head in ensembles; synthetic confident-wrong "
                "pooled at most same-set v14 (stricter than "
                "iter19); synthetic is not real accuracy; "
                "coordinator scores at most one picked candidate "
                "once on new pristine data, never all221",
        "preregistration": "iter20-coord/PREREGISTRATION-iter20.md",
        "selection_seeds": SELECTION_SEEDS,
        "gate_definition": GATE_DEFINITION,
        "baseline": "v14 point head G36e1a10 plus bar head F2e2a275 "
                    "plus bar DP gamma 2.0 plus tau 0.55",
        "score_formula": "0.25 expanded auto macro occupied + 0.15 "
                         "expanded auto macro per-point + 0.20 "
                         "synthetic hard pooled jitter occupied + "
                         "0.15 synthetic shadow jitter occupied + "
                         "0.10 synthetic general jitter per-point + "
                         "0.15 synthetic close jitter occupied "
                         "(expanded terms development-set)",
        "bar_head_sha256_arrays": frozen_hash,
        "members": meta, "member_timing": timing,
        "selection_render_seconds": render_s,
        "wall_seconds": time.time() - wall0,
        "ranking_by_score": ranked,
        "eligible_adoptable_in_principle": eligible,
        "chosen_candidate": chosen,
        "recommendation": ("pick " + chosen
                           + " for one coordinator pristine "
                           "honest-check; not adopted yet"
                           if chosen else "reject all, keep v14"),
        "models": rows,
    }
    out_name = ("metrics-iter20-ensemble-smoke.json" if smoke
                else "metrics-iter20-ensemble.json")
    with open(os.path.join(HERE, out_name), "w") as f:
        json.dump(out, f, indent=1)
    if chosen and not smoke:
        spec = {
            "candidate": chosen,
            "kind": rows[chosen]["kind"],
            "weights": rows[chosen]["weights"],
            "d4_weight": rows[chosen]["d4_weight"],
            "gate": rows[chosen]["gate"],
            "gate_definition": GATE_DEFINITION,
            "temperature_after_combination": 1.12,
            "bar": "single frozen F2e2a275, never averaged or gated",
            "bar_dp_gamma": 2.0, "bar_margin_tau": 0.55,
            "decline_threshold": 0.6,
            "members": {m: {"file": meta[m]["file"],
                            "file_sha256": meta[m]["file_sha256"],
                            "bytes": meta[m]["bytes"],
                            "point_params": meta[m]["point_params"]}
                        for m in rows[chosen]["weights"]},
            "bar_reference": meta["_bar_reference"],
            "bar_head_sha256_arrays": frozen_hash,
            "integration": rows[chosen]["integration"],
            "selection_score": rows[chosen]["score"],
            "selection_score_minus_v14":
                rows[chosen]["score_minus_v14"],
            "note": "expanded94 numbers are development-set; "
                    "synthetic is not real accuracy; mandatory "
                    "review retained; score once on new pristine "
                    "data only, do not tune on it",
        }
        with open(os.path.join(HERE, "candidate-spec-iter20.json"),
                  "w") as f:
            json.dump(spec, f, indent=1)
    for name in ["v14"] + ranked:
        r = rows[name]
        ea = r["expanded94_auto_development_set"]
        em = r["expanded94_manual_development_set"]
        ev = r["synthetic"]
        g = ev["general"]["auto_jitter"]
        c = ev["close_pooled"]["auto_jitter"]
        t = ev["targeted_pooled"]["auto_jitter"]
        sh = ev["targeted_by_set"]["shadow"]["auto_jitter"]
        hp = ev["hard_pooled"]["auto_jitter"]
        print(f"{name} {r['kind']} {r['weights']} score "
              f"{r['score']:.4f} d {r['score_minus_v14']:+.4f} "
              f"guard {r['guardrails_pass']} adoptable "
              f"{r['adoptable_in_principle']} failed "
              f"{r['failed_guardrails']} | exp auto {ea['exact']} "
              f"pp {100*ea['per_point']:.1f} occ "
              f"{100*ea['occupied_accuracy']:.1f} empty "
              f"{100*ea['empty_accuracy']:.1f} macro "
              f"{100*ea['macro_per_point']:.1f}/"
              f"{100*ea['macro_occupied_accuracy']:.1f} loso-pp "
              f"{100*ea['loso_macro_pp_min']:.1f}-"
              f"{100*ea['loso_macro_pp_max']:.1f} loso-occ "
              f"{100*ea['loso_macro_occ_min']:.1f}-"
              f"{100*ea['loso_macro_occ_max']:.1f} flips "
              f"{ea['sign_flips']} corr {ea['mean_corrections']:.2f} "
              f"decline {100*ea['decline_rate']:.0f} cw "
              f"{ea['confident_wrong']} (development-set) | exp man "
              f"{em['exact']} pp {100*em['per_point']:.1f} occ "
              f"{100*em['occupied_accuracy']:.1f} decline "
              f"{100*em['decline_rate']:.0f} cw "
              f"{em['confident_wrong']} (development-set) | syn gen "
              f"jit pp {100*g['per_point_raw']:.1f} occ "
              f"{100*g['occupied_accuracy']:.1f} exact "
              f"{g['raw_board_exact_count']}/{g['boards']} | close "
              f"jit pp {100*c['per_point_raw']:.1f} occ "
              f"{100*c['occupied_accuracy']:.1f} exact "
              f"{c['raw_board_exact_count']}/{c['boards']} | targ "
              f"jit pp {100*t['per_point_raw']:.1f} occ "
              f"{100*t['occupied_accuracy']:.1f} exact "
              f"{t['raw_board_exact_count']}/{t['boards']} | shadow "
              f"jit pp {100*sh['per_point_raw']:.1f} occ "
              f"{100*sh['occupied_accuracy']:.1f} exact "
              f"{sh['raw_board_exact_count']}/{sh['boards']} | "
              f"hard17 jit pp "
              f"{100*ev['hard17']['auto_jitter']['per_point_raw']:.1f} "
              f"occ {100*ev['hard17']['auto_jitter']['occupied_accuracy']:.1f} "
              f"exact {ev['hard17']['auto_jitter']['raw_board_exact_count']}/"
              f"{ev['hard17']['auto_jitter']['boards']} | hard18 jit "
              f"pp {100*ev['hard18']['auto_jitter']['per_point_raw']:.1f} "
              f"occ {100*ev['hard18']['auto_jitter']['occupied_accuracy']:.1f} "
              f"exact {ev['hard18']['auto_jitter']['raw_board_exact_count']}/"
              f"{ev['hard18']['auto_jitter']['boards']} | hard pooled "
              f"occ {100*hp['occupied_accuracy']:.1f} exact "
              f"{hp['raw_board_exact_count']}/{hp['boards']} | "
              f"conf-wrong {r['synthetic_confident_wrong_pooled']}")
    print("recommendation", out["recommendation"])


if __name__ == "__main__":
    main()
