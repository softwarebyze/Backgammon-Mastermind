#!/usr/bin/env python3
"""Iteration 17 pseudo-label redo, clean version. See PROTOCOL.

Teacher v14 only. Pseudo sources and eval sources are disjoint
expanded94 subsets; pristine22/all221/expanded94 whole are never
scored. No hand count labels in training (sanitized rows asserted).
Decline 0.6 plus bar margin tau 0.55 in every cell. Japan excluded.
Threads capped at 2. No em dashes.
"""
import collections
import glob
import hashlib
import importlib.util
import json
import os
import sys
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
LABELS = os.path.expanduser(
    "~/workspace/goals/backgammon-mastermind-board-scanner/"
    "hidden_files/real-eval-labels.jsonl")
V14_MODEL = os.path.join(ROOT, "iter14-train",
                         "model_v14_candidateG36e1a10.npz")
V14_SHA = ("844adc8fbd7deb070057cfb89ba2bd1274d3023075b5b019d65628d"
           "2c23884a3")
BAR_SHA = ("287be1e4b0c501f96bf4adbc2fb5dba2b0cbb83b00ed7a8d5de9b3"
           "307a99c52c")
DECLINE = 0.6
TAU = 0.55
TEMPERATURE = 1.12
PSEUDO_SOURCES = {"cKO7bBCb7II", "Ow_-WNcpLKo", "a-NjHUOIo8w",
                  "5iOq4qCi-mM", "spW1KHxS2lU", "7KmvYPa0kus",
                  "b8Ncyz-tht0"}
EVAL_SOURCES = {"41aNoSehfZw", "6KkgZf582ro", "rACn3XKLOMM",
                "PPu38oxZNaE", "d6rmNTK5zH8", "DZvi938AG-k"}
EXPANDED94 = PSEUDO_SOURCES | EVAL_SOURCES | {"wikimedia-commons"}
PRISTINE22 = {"tFaiykSfdDc", "u5WTdp-ocs8", "lfNwFaHHJJA",
              "VXyb8EFtPTQ", "d9osKFbHtVA"}
JAPAN = "F12tRMaLh6w"
HEIGHT_W = {0: 1.0, 1: 2.6, 2: 3.6, 3: 3.8, 4: 4.4}
POINT_TRAY = list(range(24)) + [26, 27]
ALPHAS = (0.05, 0.10, 0.20)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path))
    spec.loader.exec_module(mod)
    return mod


harness = load("eval_real", os.path.join(ROOT, "iter3-eval",
                                         "eval_real.py"))
bar = load("bar_dp", os.path.join(ROOT, "iter16-train", "bar_dp.py"))
inf = load("inference_v14", os.path.join(
    ROOT, "iter14-train", "sim-prototype-v14", "inference_v14.py"))
train16 = load("train_v16", os.path.join(
    ROOT, "iter16-train", "sim-prototype-v16", "train_v16.py"))
P = train16.P


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def key(row):
    return row["source_id"] + "|" + os.path.basename(row["frame_path"])


def assert_protocol():
    assert not (PSEUDO_SOURCES & EVAL_SOURCES)
    assert PSEUDO_SOURCES | EVAL_SOURCES | {"wikimedia-commons"} \
        == EXPANDED94 and len(EXPANDED94) == 14
    assert not ((PSEUDO_SOURCES | EVAL_SOURCES) & PRISTINE22)
    assert JAPAN not in PSEUDO_SOURCES | EVAL_SOURCES
    assert "d1bnF87b-co" not in PSEUDO_SOURCES | EVAL_SOURCES
    assert "wikimedia-commons" not in PSEUDO_SOURCES | EVAL_SOURCES
    assert DECLINE == 0.6 and TAU == 0.55 and TEMPERATURE == 1.12
    assert bar.CANDIDATE_CONFIG["bar_pair_gamma"] == 2.0
    assert bar.CANDIDATE_CONFIG["bar_single_obs"] is True
    assert sha256_file(V14_MODEL) == V14_SHA, "teacher is not v14"
    cfg = json.load(open(os.path.join(
        ROOT, "iter14-train", "candidate-config-v14.json")))
    assert cfg["model_file_sha256"] == V14_SHA
    assert cfg["decline_threshold"] == DECLINE
    assert cfg["decode"]["bar_margin_tau"] == TAU
    assert cfg["temperature"] == TEMPERATURE


def read_rows():
    rows = []
    with open(LABELS) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            if "status" in r:
                rows.append(r)
    return rows


def manual_corners_map(rows):
    refit_raw = json.load(open(os.path.join(
        ROOT, "iter8-corners", "corners-refit-iter8.json")))
    refit = {k: v["board_corners_px_refit_iter8"]
             for k, v in refit_raw.items()
             if isinstance(v, dict)
             and "board_corners_px_refit_iter8" in v}
    out = {}
    for r in rows:
        if r["status"] != "labeled":
            continue
        c = refit.get(key(r), r.get("board_corners_px"))
        if c:
            out[key(r)] = c
    return out


def collect_pseudo_frames(rows, manual):
    """Sanitized pseudo frame list. No hand count labels survive."""
    allowed = ("source_id", "status", "frame_path",
               "board_corners_px")
    sanitized = [{k: r.get(k) for k in allowed} for r in rows
                 if r["source_id"] in PSEUDO_SOURCES]
    for r in sanitized:
        assert set(r) == set(allowed)
        assert not ({"points", "bar", "borne_off", "positive_color",
                     "negative_color", "positive_is_lighter"}
                    & set(r))
    known_paths = {r["frame_path"] for r in rows}
    frames = []
    # Labeled-status frames, labels unread.
    for r in sanitized:
        if r["status"] != "labeled":
            continue
        c = manual.get(key(r), r["board_corners_px"])
        assert c, key(r)
        frames.append(dict(source_id=r["source_id"],
                           frame_path=r["frame_path"], corners=c,
                           origin="labeled_status_label_unread"))
    # Extra on-disk frames in no label row.
    by_dir = collections.defaultdict(list)
    for r in sanitized:
        if r["status"] == "labeled":
            by_dir[os.path.dirname(r["frame_path"])].append(r)
    extra = []
    for src in sorted(PSEUDO_SOURCES):
        for pat in (os.path.join(ROOT, "data", src, "*.jpg"),
                    os.path.join(ROOT, "data", src + "-1080p",
                                 "*.jpg")):
            for path in sorted(glob.glob(pat)):
                path = os.path.abspath(path)
                if path in known_paths:
                    continue
                d = os.path.dirname(path)
                lab = by_dir.get(d, [])
                assert lab, path
                corner_sets = {json.dumps(
                    manual.get(key(r), r["board_corners_px"]))
                    for r in lab}
                assert len(corner_sets) == 1, (path, corner_sets)
                size = Image.open(path).size
                lab_size = Image.open(lab[0]["frame_path"]).size
                assert size == lab_size, (path, size, lab_size)
                extra.append(dict(
                    source_id=src, frame_path=path,
                    corners=json.loads(corner_sets.pop()),
                    origin="extra_unlabeled"))
    frames.extend(extra)
    assert all(f["source_id"] in PSEUDO_SOURCES for f in frames)
    assert not ({f["source_id"] for f in frames} & EVAL_SOURCES)
    return frames


def teacher_pseudo(frames):
    model = harness.StripModel(
        os.path.join(ROOT, "iter14-train", "sim-prototype-v14",
                     "inference_v14.py"), V14_MODEL)
    kept, excluded = [], []
    for f in frames:
        arr = harness.warp_frame(f["frame_path"], f["corners"])
        probs = model.predict_probs(arr)  # model space, T 1.12
        counts, chosen = bar.decode_totals_dp_bar(
            probs, bar.CANDIDATE_CONFIG)
        slack = int(counts[26] - counts[27])
        mean_chosen = float(chosen[:26].mean())
        rec = dict(f, pseudo_counts=[int(v) for v in counts[:24]],
                   bar_counts=[int(counts[24]), int(counts[25])],
                   chosen=[float(v) for v in chosen[:26]],
                   slack=slack, mean_chosen=mean_chosen)
        if mean_chosen < 0.35 or slack > 12:
            excluded.append(rec)
        else:
            kept.append(rec)
    return kept, excluded


def pseudo_rows(kept):
    """6 variants per frame: feats (rows,26,FEAT_DIM), labels26,
    strip_factor. Tray weight 0."""
    rng = np.random.default_rng(171717)
    feats, labels, factors = [], [], []
    shifts = [(0, 0), (3, -2), (-3, 2), (5, 3), (-5, -3), (0, 0)]
    for i, rec in enumerate(kept):
        arr = harness.warp_frame(rec["frame_path"], rec["corners"])
        lab26 = np.zeros(26, dtype=np.int64)
        lab26[:24] = rec["pseudo_counts"]
        fac = np.zeros(26, dtype=np.float32)
        for s in range(24):
            ch = rec["chosen"][s]
            if ch >= 0.30:
                fac[s] = HEIGHT_W.get(abs(int(lab26[s])), 4.4) * ch
        for v, (dx, dy) in enumerate(shifts):
            a = arr
            if v == 5:  # photometric variant, seeded
                gamma = float(rng.uniform(0.85, 1.18))
                bright = float(rng.uniform(-12, 12))
                noise = rng.normal(0, 4.0, arr.shape)
                a = np.clip(255.0 * (arr.astype(np.float64)
                                     / 255.0) ** gamma
                            + bright + noise, 0, 255).astype(np.uint8)
            f = inf.extract_features(a, dx=dx, dy=dy)
            feats.append(f[POINT_TRAY])
            labels.append(lab26)
            factors.append(fac)
    return (np.array(feats), np.array(labels),
            np.array(factors, dtype=np.float32))


def synth_rows(total_boards, seed0, themes, mix, label):
    feats, labels, counts = P.gen_mix(
        total_boards, mix, seed0=seed0, themes=themes,
        variants=("id", "auto_jitter"), workers=2, label=label)
    return feats, labels, counts


def strip_factor_synth(labels26):
    fac = np.ones(labels26.shape, dtype=np.float32)
    ah = np.abs(labels26)
    for h, w in HEIGHT_W.items():
        m = np.zeros_like(ah, dtype=bool)
        m[:, :24] = ah[:, :24] == h
        fac[m] = w
    m = np.zeros_like(ah, dtype=bool)
    m[:, :24] = ah[:, :24] >= 5
    fac[m] = 4.4
    fac[:, 24:] = np.where(labels26[:, 24:] != 0, 1.5, 1.0)
    return fac


def eval_feats(rows, corners_map):
    feats = []
    for r in rows:
        assert r["source_id"] in EVAL_SOURCES
        arr = harness.warp_frame(r["frame_path"], corners_map[key(r)])
        feats.append(inf.extract_features(arr))
    return np.array(feats)


def predict_from_feats(point_params, bar_params, feats):
    probs = np.empty((len(feats), 28, 17), dtype=np.float64)
    for i in range(len(feats)):
        p = inf.forward(point_params, feats[i])
        bp = inf.forward(bar_params, feats[i][24:26]).mean(
            axis=0, keepdims=True)
        p[24:26] = bp
        probs[i] = inf.apply_temperature(p, TEMPERATURE)
    return probs


def stats_eval(rows, probs):
    recs = []
    for i, r in enumerate(rows):
        assert r["source_id"] in EVAL_SOURCES
        sign = 1 if r.get("positive_is_lighter", True) else -1
        lp = harness.probs_to_label_space(probs[i], sign)
        dp, chosen = bar.decode_totals_dp_bar(
            lp, bar.CANDIDATE_CONFIG)
        q = np.sort(np.asarray(lp[24], dtype=float))
        margin = float(q[-1] - q[-2])
        declined = bool(chosen[:26].min() < DECLINE
                        or margin < TAU)
        recs.append(dict(source_id=r["source_id"],
                         truth=harness.label_strips(r), pred=dp,
                         chosen=chosen, margin=margin,
                         declined=declined))
    def agg(rs):
        pred = np.array([x["pred"] for x in rs])
        truth = np.array([x["truth"] for x in rs])
        exact = ~(pred[:, :26] != truth[:, :26]).any(axis=1)
        occ = truth[:, :24] != 0
        nz = truth[:, 24:26] != 0
        declined = np.array([x["declined"] for x in rs])
        return {
            "n": len(rs),
            "sources": len({x["source_id"] for x in rs}),
            "exact": f"{int(exact.sum())}/{len(rs)}",
            "exact_count": int(exact.sum()),
            "per_point": float((pred[:, :24]
                                == truth[:, :24]).mean()),
            "mean_corrections": float(
                (pred[:, :26] != truth[:, :26]).sum(1).mean()),
            "occupied_accuracy": float(
                (pred[:, :24][occ] == truth[:, :24][occ]).mean()),
            "empty_accuracy": float(
                (pred[:, :24][~occ] == 0).mean()),
            "decline_rate": float(declined.mean()),
            "confident_wrong": int(((~declined) & ~exact).sum()),
            "bar_nonzero": f"{int((nz & (pred[:, 24:26] == truth[:, 24:26])).sum())}/{int(nz.sum())}",
            "bar_empty_to_occupied": int(
                ((~nz) & (pred[:, 24:26] != 0)).sum()),
            "sign_flips": int((occ & (pred[:, :24] != 0)
                               & ((pred[:, :24] > 0)
                                  != (truth[:, :24] > 0))).sum()),
        }
    out = agg(recs)
    by = collections.defaultdict(list)
    for x in recs:
        by[x["source_id"]].append(x)
    per = {s: agg(v) for s, v in sorted(by.items())}
    out["macro_per_point"] = float(np.mean(
        [v["per_point"] for v in per.values()]))
    out["macro_occupied_accuracy"] = float(np.mean(
        [v["occupied_accuracy"] for v in per.values()]))
    out["by_source"] = {s: {k: v[k] for k in (
        "n", "exact", "per_point", "occupied_accuracy",
        "mean_corrections")} for s, v in per.items()}
    return out


def main():
    t0 = time.time()
    assert_protocol()
    rows = read_rows()
    manual = manual_corners_map(rows)
    frames = collect_pseudo_frames(rows, manual)
    print("pseudo frames candidate", len(frames),
          collections.Counter(f["origin"] for f in frames),
          collections.Counter(f["source_id"] for f in frames),
          flush=True)
    kept, excluded = teacher_pseudo(frames)
    print("pseudo kept", len(kept), "excluded by gates",
          len(excluded), flush=True)
    with open(os.path.join(HERE, "pseudo-labels-iter17.jsonl"),
              "w") as fh:
        for rec in kept + excluded:
            fh.write(json.dumps({
                "source_id": rec["source_id"],
                "frame": os.path.basename(rec["frame_path"]),
                "origin": rec["origin"],
                "kept": rec in kept,
                "pseudo_counts_model_space": rec["pseudo_counts"],
                "bar_counts": rec["bar_counts"],
                "mean_chosen": rec["mean_chosen"],
                "slack": rec["slack"]}) + "\n")
    p_feats, p_labels, p_fac = pseudo_rows(kept)
    print("pseudo rows", p_feats.shape, flush=True)

    v14 = train16.load_npz(V14_MODEL)
    v14_point = {k: v14["point_" + k] for k in inf.PARAM_KEYS}
    bar_params = {k: v14["bar_" + k] for k in inf.PARAM_KEYS}
    assert train16.bar_hash(bar_params) == BAR_SHA

    # Synthetic: shared replay, control extra, selection.
    P.sample_position = train16.sample_position_v16
    themes = train16.mixed_train_themes_v16()
    sh_f, sh_l, sh_c = synth_rows(350, 1717100, themes,
                                  train16.MIX, "iter17 shared synth")
    # Control extra rows matched to pseudo row count (2 rows/board).
    extra_boards = int(np.ceil(len(p_labels) / 2))
    ex_f, ex_l, ex_c = synth_rows(extra_boards, 1717200, themes,
                                  train16.MIX, "iter17 control synth")
    P.sample_position = train16.ORIG_SAMPLE_POSITION
    test_themes = (P.TEST_THEMES * 10 + P.REAL_BOARD_THEMES
                   + P.HARD_PAIR_THEMES + P.MALTA_OSLO_THEMES)
    te_f, te_l, te_c = synth_rows(
        200, 1717300, test_themes,
        (("clean", "mild", 0.7), ("train", "mild", 0.3)),
        "iter17 selection synth")
    print("synth shared", sh_f.shape, "extra", ex_f.shape,
          "test", te_f.shape, "render+teacher s",
          round(time.time() - t0), flush=True)

    sh_lab26 = sh_l[:, POINT_TRAY].astype(np.int64)
    sh_feats26 = sh_f[:, POINT_TRAY]
    ex_lab26 = ex_l[:, POINT_TRAY].astype(np.int64)[:len(p_labels)]
    ex_feats26 = ex_f[:, POINT_TRAY][:len(p_labels)]
    assert len(ex_lab26) == len(p_labels)
    weights = P.class_weights_for(sh_l)

    datasets = {
        "P": (np.concatenate([sh_feats26, p_feats]),
              np.concatenate([sh_lab26, p_labels]),
              np.concatenate([strip_factor_synth(sh_lab26), p_fac])),
        "C": (np.concatenate([sh_feats26, ex_feats26]),
              np.concatenate([sh_lab26, ex_lab26]),
              np.concatenate([strip_factor_synth(sh_lab26),
                              strip_factor_synth(ex_lab26)])),
    }
    assert len(datasets["P"][1]) == len(datasets["C"][1])

    # Eval subset feats, both corner modes.
    eval_rows = [r for r in rows if r["status"] == "labeled"
                 and r["source_id"] in EVAL_SOURCES]
    assert len(eval_rows) == 44, len(eval_rows)
    assert not ({r["source_id"] for r in eval_rows}
                & PSEUDO_SOURCES)
    auto = {}
    for name in ("iter6-combined/auto-corners-108.json",
                 "iter7-data/auto-corners-pristine-iter7.json"):
        auto.update(json.load(open(os.path.join(ROOT, name))))
    assert all(key(r) in auto for r in eval_rows)
    assert all(key(r) in manual for r in eval_rows)
    eval_feats_by_mode = {
        "manual": eval_feats(eval_rows, manual),
        "auto": eval_feats(eval_rows, auto)}

    def evaluate(point_params):
        syn = train16.synthetic_point_eval(point_params, te_f, te_l)
        ev = {}
        for mode, feats in eval_feats_by_mode.items():
            probs = predict_from_feats(point_params, bar_params,
                                       feats)
            ev[mode] = stats_eval(eval_rows, probs)
        return syn, ev

    results = {
        "protocol": "PROTOCOL-pseudo-iter17.md",
        "teacher": "v14 G36e1a10 sha256 " + V14_SHA,
        "decline": DECLINE, "tau": TAU,
        "temperature": TEMPERATURE,
        "pseudo_sources": sorted(PSEUDO_SOURCES),
        "eval_sources": sorted(EVAL_SOURCES),
        "eval_note": "eval44 is a development-set subset of "
                     "expanded94, source-disjoint from pseudo "
                     "training; pristine22/all221/expanded94 whole "
                     "never scored",
        "pseudo_frames_candidate": len(frames),
        "pseudo_frames_kept": len(kept),
        "pseudo_frames_excluded_gates": len(excluded),
        "pseudo_by_source_kept": dict(collections.Counter(
            r["source_id"] for r in kept)),
        "pseudo_rows": int(len(p_labels)),
        "synthetic_counts": {"shared": sh_c, "extra": ex_c,
                             "test": te_c},
        "models": {}}
    syn, ev = evaluate(v14_point)
    results["models"]["v14"] = {"synthetic": syn, "eval44": ev}
    print("v14 eval44 auto", ev["auto"]["exact"],
          round(ev["auto"]["per_point"], 4),
          round(ev["auto"]["occupied_accuracy"], 4),
          "manual", ev["manual"]["exact"],
          round(ev["manual"]["per_point"], 4), flush=True)

    for arm in ("P", "C"):
        feats, labels, fac = datasets[arm]
        rng = np.random.default_rng(17190)
        model = P.CNN(rng)
        for k in inf.PARAM_KEYS:
            model.p[k] = v14_point[k].copy()
        train_rng = np.random.default_rng(17191)
        for epoch, lr in ((1, 0.00010), (2, 0.00007)):
            loss, mean_p = train16.train_one_epoch(
                model, feats, labels, train_rng, lr, weights, fac,
                36.0)
            print(arm, "epoch", epoch, "loss", round(loss, 4),
                  flush=True)
        for alpha in ALPHAS:
            name = f"{arm}a{int(round(alpha * 100)):02d}"
            params = {k: (alpha * model.p[k]
                          + (1.0 - alpha) * v14_point[k]
                          ).astype(np.float32)
                      for k in inf.PARAM_KEYS}
            path = os.path.join(
                HERE, f"model_pseudo17_candidate{name}.npz")
            out = {}
            for k in inf.PARAM_KEYS:
                out["point_" + k] = params[k]
                out["bar_" + k] = bar_params[k]
            np.savez_compressed(path, **out)
            saved = train16.load_npz(path)
            saved_bar = {k: saved["bar_" + k]
                         for k in inf.PARAM_KEYS}
            assert train16.bar_hash(saved_bar) == BAR_SHA
            assert all(np.array_equal(saved_bar[k], bar_params[k])
                       for k in inf.PARAM_KEYS)
            syn, ev = evaluate(params)
            results["models"][name] = {
                "arm": arm, "alpha_toward_trained": alpha,
                "model_file": os.path.basename(path),
                "bar_byte_equal_F2e2a275": True,
                "synthetic": syn, "eval44": ev}
            print(name, "eval44 auto", ev["auto"]["exact"],
                  round(ev["auto"]["per_point"], 4),
                  round(ev["auto"]["occupied_accuracy"], 4),
                  "decline", ev["auto"]["decline_rate"],
                  "cw", ev["auto"]["confident_wrong"],
                  "manual", ev["manual"]["exact"],
                  round(ev["manual"]["per_point"], 4),
                  "syn jit pp",
                  round(syn["auto_jitter"]["per_point_raw"], 4),
                  "syn cw", syn["auto_jitter"]["confident_wrong"],
                  flush=True)

    # Selection per protocol.
    base = results["models"]["v14"]
    ba, bm = base["eval44"]["auto"], base["eval44"]["manual"]
    bs = base["synthetic"]["auto_jitter"]
    verdicts = {}
    for name, m in results["models"].items():
        if name == "v14":
            continue
        a, mm = m["eval44"]["auto"], m["eval44"]["manual"]
        s = m["synthetic"]["auto_jitter"]
        score = (np.mean([a["per_point"], a["macro_per_point"],
                          a["occupied_accuracy"],
                          a["macro_occupied_accuracy"]])
                 + 0.25 * s["per_point_raw"])
        guards = {
            "decline100_cw0_both_modes": bool(
                a["decline_rate"] == 1.0
                and mm["decline_rate"] == 1.0
                and a["confident_wrong"] == 0
                and mm["confident_wrong"] == 0),
            "exact_auto_at_least_v14": bool(
                a["exact_count"] >= ba["exact_count"]),
            "exact_manual_at_least_v14": bool(
                mm["exact_count"] >= bm["exact_count"]),
            "macro_pp_occ_auto_within_0.01": bool(
                a["macro_per_point"] >= ba["macro_per_point"] - 0.01
                and a["macro_occupied_accuracy"]
                >= ba["macro_occupied_accuracy"] - 0.01),
            "synthetic_pp_within_0.005": bool(
                s["per_point_raw"] >= bs["per_point_raw"] - 0.005),
            "synthetic_cw_at_most_v14_plus2": bool(
                s["confident_wrong"] <= bs["confident_wrong"] + 2),
            "pooled_pp_and_occ_auto_above_v14": bool(
                a["per_point"] > ba["per_point"]
                and a["occupied_accuracy"]
                > ba["occupied_accuracy"]),
        }
        verdicts[name] = {"score": float(score), "guards": guards,
                          "passes_all": bool(all(guards.values()))}
    results["selection"] = verdicts
    passers = [n for n, v in verdicts.items() if v["passes_all"]]
    results["promising"] = (
        max(passers, key=lambda n: verdicts[n]["score"])
        if passers else None)
    results["wall_seconds"] = time.time() - t0
    with open(os.path.join(HERE, "metrics-pseudo-iter17.json"),
              "w") as fh:
        json.dump(results, fh, indent=1)
    print("promising", results["promising"], "wall",
          round(results["wall_seconds"]), flush=True)


if __name__ == "__main__":
    main()
