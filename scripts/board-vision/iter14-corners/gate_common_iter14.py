#!/usr/bin/env python3
"""Shared gate logic, iter14 corners. No em dashes.

Gate families frozen in PREREGISTRATION-corners-iter14.md plus its
amendment. Selection on sim dev only in select_gate_iter14.py;
this module only defines how a gate config maps a candidate pool
to accept (prefill for per-corner confirmation) or decline
(neutral manual placement). Manual default unchanged.
"""
import math

import numpy as np

DIAG_VARIANTS = ("diag15", "diag28", "diag42", "diag_small",
                 "club_persp")
HARM_VARIANTS = ("endon", "lowangle")


def corner_dist(a, b):
    return float(np.sqrt(((np.array(a, float)
                           - np.array(b, float)) ** 2).sum(1)).mean())


def rim_verified_init(cand, D, A):
    rim = cand.get("rim") or {}
    return bool(rim.get("returned")
                and rim.get("displacement_px") is not None
                and rim["displacement_px"] <= D
                and (rim.get("axis_score") or 0) >= A)


def select_rim_only(pool, D, A):
    """Refined quad of verified init with smallest displacement."""
    best = None
    for cand in pool:
        if cand["kind"] not in ("reranker", "line"):
            continue
        if not rim_verified_init(cand, D, A):
            continue
        key = (cand["rim"]["displacement_px"],
               -(cand["rim"].get("axis_score") or 0))
        if best is None or key < best[0]:
            best = (key, cand)
    if best is None:
        return None
    init = best[1]
    refined = init["rim"]["refined_corners"]
    # The refined candidate record, if present, carries its error.
    match = [c for c in pool
             if c["kind"] in ("rim_from_reranker", "rim_from_line")
             and corner_dist(c["corners"], refined) < 0.6]
    return dict(corners=refined, init_kind=init["kind"],
                rotation_deg=init.get("rotation_deg"),
                line_rank=init.get("line_rank"),
                displacement_px=init["rim"]["displacement_px"],
                axis_score=init["rim"].get("axis_score"),
                rims=init["rim"].get("rims"),
                err_px=match[0]["err_px"] if match else None,
                ordered_err_px=(match[0]["ordered_err_px"]
                                if match else None),
                catastrophic=(match[0]["catastrophic"]
                              if match else None))


def rim_condition_ok(cand, condition):
    if condition == "none":
        return True
    if cand["kind"] in ("rim_from_reranker", "rim_from_line"):
        rims = cand.get("init_rims")
        returned = True
        disp = cand.get("init_displacement_px")
        axis = cand.get("init_axis_score") or 0
    else:
        rim = cand.get("rim") or {}
        rims = rim.get("rims")
        returned = bool(rim.get("returned"))
        disp = rim.get("displacement_px")
        axis = rim.get("axis_score") or 0
    if condition == "rims12_or_returned":
        return bool(returned or (rims is not None and rims >= 12))
    if condition == "rim_verified_40_28":
        return bool(returned and disp is not None and disp <= 40
                    and axis >= 28)
    raise ValueError(condition)


def select_quad_score(pool, T, M, rim_condition):
    """Highest quad old_score candidate, gated by T, margin, rim."""
    if not pool:
        return None
    ranked = sorted(pool, key=lambda c: -c.get("quad_score", -999))
    top = ranked[0]
    distinct = [c for c in ranked[1:]
                if corner_dist(c["corners"], top["corners"]) > 80]
    margin = (top.get("quad_score", -999)
              - distinct[0].get("quad_score", -999)) if distinct \
        else 999.0
    accept = bool(top.get("quad_score", -999) >= T
                  and margin >= M
                  and rim_condition_ok(top, rim_condition))
    if not accept:
        return dict(accepted=False, top_kind=top["kind"],
                    top_quad_score=top.get("quad_score"),
                    margin=round(float(margin), 2),
                    top_err_px=top.get("err_px"))
    return dict(accepted=True, corners=top["corners"],
                kind=top["kind"],
                rotation_deg=top.get("rotation_deg"),
                line_rank=top.get("line_rank"),
                quad_score=top.get("quad_score"),
                margin=round(float(margin), 2),
                err_px=top.get("err_px"),
                ordered_err_px=top.get("ordered_err_px"),
                catastrophic=top.get("catastrophic"))


def apply_gate(pool, config):
    """Return dict with accepted bool and selection details."""
    if config["family"] == "rim_only":
        sel = select_rim_only(pool, config["D"], config["A"])
        if sel is None:
            return dict(accepted=False)
        sel = dict(sel)
        sel["accepted"] = True
        return sel
    if config["family"] == "quad_score":
        return select_quad_score(pool, config["T"], config["M"],
                                 config["rim_condition"])
    if config["family"] == "decline_all":
        return dict(accepted=False)
    raise ValueError(config)


def summarize_gate(records, config, variant_key="variant"):
    """records: sim or real records with candidates and err fields."""
    out = {}
    groups = {}
    for rec in records:
        groups.setdefault(rec[variant_key], []).append(rec)
    groups["all"] = records
    diag = [r for r in records
            if r.get(variant_key) in DIAG_VARIANTS]
    if diag:
        groups["diag_plus_club"] = diag
    harm = [r for r in records
            if r.get(variant_key) in HARM_VARIANTS]
    if harm:
        groups["harm_endon_lowangle"] = harm
    for name, recs in groups.items():
        sels = [apply_gate(r["candidates"], config) for r in recs]
        acc = [s for s in sels if s.get("accepted")]
        errs = [s["err_px"] for s in acc if s.get("err_px") is not None]
        out[name] = dict(
            n=len(recs), accepted=len(acc),
            accept_rate=round(len(acc) / max(len(recs), 1), 3),
            declined=len(recs) - len(acc),
            accepted_mean_err_px=(round(float(np.mean(errs)), 1)
                                  if errs else None),
            accepted_median_err_px=(round(float(np.median(errs)), 1)
                                    if errs else None),
            accepted_within_50=sum(1 for e in errs if e < 50),
            catastrophic_accepted=sum(
                1 for s in acc if s.get("catastrophic")),
            false_accepts=[dict(
                variant=r.get(variant_key),
                seed=r.get("seed"), source_id=r.get("source_id"),
                err_px=s.get("err_px"),
                kind=s.get("kind") or s.get("init_kind"))
                for r, s in zip(recs, sels)
                if s.get("accepted") and s.get("catastrophic")])
    return out


def candidate_summary(records, variant_key="variant"):
    """Baselines: base pick, multirot predicted-err pick, oracle,
    quad-score top pick ungated, line best, rim return rate."""
    groups = {}
    for rec in records:
        groups.setdefault(rec[variant_key], []).append(rec)
    groups["all"] = records
    diag = [r for r in records
            if r.get(variant_key) in DIAG_VARIANTS]
    if diag:
        groups["diag_plus_club"] = diag
    out = {}
    for name, recs in groups.items():
        def pick_err(fn):
            errs = []
            for r in recs:
                cand = fn(r["candidates"])
                if cand is not None:
                    errs.append(cand["err_px"])
            if not errs:
                return dict(n=0)
            e = np.array(errs, float)
            return dict(n=len(errs), mean_px=round(float(e.mean()), 1),
                        median_px=round(float(np.median(e)), 1),
                        within_50=int((e < 50).sum()),
                        catastrophic=int((e > 100).sum()))
        out[name] = dict(
            n=len(recs),
            base_reranker=pick_err(lambda p: next(
                (c for c in p if c["kind"] == "reranker"
                 and c.get("rotation_deg") == 0), None)),
            multirot_predicted_err=pick_err(lambda p: min(
                [c for c in p if c["kind"] == "reranker"],
                key=lambda c: c["predicted_err_px"], default=None)),
            quad_score_top_ungated=pick_err(lambda p: max(
                p, key=lambda c: c.get("quad_score", -999),
                default=None)),
            line_best=pick_err(lambda p: next(
                (c for c in p if c["kind"] == "line"
                 and c.get("line_rank") == 0), None)),
            oracle_pool=pick_err(lambda p: min(
                p, key=lambda c: c["err_px"], default=None)),
            rim_return_rate=round(float(np.mean([
                np.mean([1.0 if (c.get("rim") or {}).get("returned")
                         else 0.0
                         for c in r["candidates"]
                         if c["kind"] in ("reranker", "line")])
                for r in recs])), 3) if recs else None,
            old_gate_tiers={
                tier: sum(1 for r in recs
                          if next(c for c in r["candidates"]
                                  if c["kind"] == "reranker"
                                  and c.get("rotation_deg") == 0
                                  )["gate_tier"] == tier)
                for tier in ("accept", "warn", "decline")},
            old_gate_catastrophic_accepted=sum(
                1 for r in recs
                if next(c for c in r["candidates"]
                        if c["kind"] == "reranker"
                        and c.get("rotation_deg") == 0)["gate_tier"]
                == "accept"
                and next(c for c in r["candidates"]
                         if c["kind"] == "reranker"
                         and c.get("rotation_deg") == 0
                         )["catastrophic"]))
    return out
