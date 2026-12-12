#!/usr/bin/env python3
"""Candidate bar-aware totals DP (iteration 10, worker 2).

Drop-in replacement for the harness decode_totals_dp in
iter3-eval/eval_real.py, with bar calibration / coupling terms.
Point strips are decoded exactly as before (summed log prob, each
side totals at most 15, borne off is slack). The bar pair is then
chosen jointly with the point totals so these terms can be applied:

  bar_flat        log-penalty per nonzero bar strip (occupancy prior
                  correction: the v8 bar head was trained on 55.5%
                  nonzero signed examples with nonzero loss x2, far
                  above the real bar occupancy rate, and no prior
                  correction was ever applied in the DP)
  bar_per         log-penalty per bar checker (count prior)
  bar_temp        extra temperature on bar log probs only
                  (bar_temp=2 halves bar evidence weight vs points)
  bar_cap         max bar count per side allowed in DP
  both_bar_gamma  penalty when both sides are on the bar at once
  slack_mu        penalty per borne-off slack checker (linear);
                  negative values penalize total checkers instead
  slack_quad      quadratic slack penalty coefficient
  bar_off_gamma   penalty per side where bar>0 and borne-off slack>0
                  for the same side (bar plus bear-off coexistence)
  bar_single_obs  score the bar pair as ONE signed observation,
                  log q(a-b), instead of the pseudo-likelihood
                  log q(a) + log q(-b). The head was trained on a
                  single signed label per crop (both-bar boards
                  excluded), so sign uncertainty in q is not
                  evidence that both sides are on the bar. The
                  pseudo-likelihood reads a bimodal q(+1)/q(-1)
                  split as both sides present whenever q(0) is
                  small; that is the main empty-bar false positive
                  mechanism found in iteration 10.
  bar_pair_gamma  with bar_single_obs, penalty per matched pair
                  min(a, b) on top of the net signed count score

With all terms zero / bar_temp=1 / bar_cap=8 this reproduces the
harness DP exactly (verified in analyze_bar.py against stored
per-frame predictions on expanded94).

Input probs_label: (28, 17) or (N, 28, 17), label space, class
index c = signed count c - 8. Returns counts (28,) or (N, 28)
with strips 26/27 filled with inferred borne off, matching the
harness convention. No em dashes.
"""
import numpy as np

LABEL_OFFSET = 8
NEG = -1e18

DEFAULT_CONFIG = dict(bar_flat=0.0, bar_per=0.0, bar_temp=1.0,
                      bar_cap=8, both_bar_gamma=0.0, slack_mu=0.0,
                      slack_quad=0.0, bar_off_gamma=0.0,
                      bar_single_obs=False, bar_pair_gamma=0.0)

# Iteration 10 candidate, selected on fresh synthetic plus
# expanded94 macro / nested LOSO only (see RESULTS-bar-iter10.md).
# Single signed observation score with a matched-pair penalty.
# slack_mu=0.1 is a separate optional total prior, default off:
# it helped expanded94 corrections but raised manual FP and
# synthetic corrections slightly, so it is not in the candidate.
CANDIDATE_CONFIG = dict(DEFAULT_CONFIG, bar_single_obs=True,
                        bar_pair_gamma=2.0)


def point_dp(logp):
    """DP over 24 point strips. logp (N,28,17).

    Returns dp (N,16,16) best point score for each (pos,neg) total
    and choices (24,N,16,16) int8 count chosen at each strip layer
    for reconstruction.
    """
    n = len(logp)
    dp = np.full((n, 16, 16), NEG)
    dp[:, 0, 0] = 0.0
    choices = np.zeros((24, n, 16, 16), dtype=np.int8)
    for s in range(24):
        cand = np.full((17, n, 16, 16), NEG)
        for ci, c in enumerate(range(-8, 9)):
            dpos = c if c > 0 else 0
            dneg = -c if c < 0 else 0
            cand[ci, :, dpos:, dneg:] = (
                dp[:, :16 - dpos, :16 - dneg]
                + logp[:, s, c + LABEL_OFFSET][:, None, None])
        best = cand.argmax(axis=0)
        dp = cand.max(axis=0)
        choices[s] = (best - LABEL_OFFSET).astype(np.int8)
    return dp, choices


def reconstruct_points(choices, pos, neg):
    """choices (24,N,16,16), pos/neg (N,) end totals -> (N,24)."""
    n = choices.shape[1]
    out = np.zeros((n, 24), dtype=int)
    rows = np.arange(n)
    p, q = pos.copy(), neg.copy()
    for s in range(23, -1, -1):
        c = choices[s, rows, p, q].astype(int)
        out[:, s] = c
        p = p - np.where(c > 0, c, 0)
        q = q - np.where(c < 0, -c, 0)
    return out


def decode_batch(probs_label, config=None, point_cache=None):
    """Batched bar-aware totals DP. probs (N,28,17) -> counts (N,28).

    point_cache may carry (dp, choices) from point_dp on the same
    probs so sweeping bar configs does not redo the point DP.
    """
    cfg = dict(DEFAULT_CONFIG)
    if config:
        cfg.update(config)
    probs = np.asarray(probs_label, dtype=np.float64)
    if probs.ndim == 2:
        probs = probs[None]
        squeeze = True
    else:
        squeeze = False
    logp = np.log(np.maximum(probs, 1e-12))
    if point_cache is None:
        dp, choices = point_dp(logp)
    else:
        dp, choices = point_cache
    n = len(probs)
    cap = int(cfg["bar_cap"])
    tbar = float(cfg["bar_temp"])
    # Bar strip scores for count a (positive side) and magnitude b
    # (negative side), shape (N, cap+1).
    a_idx = np.arange(cap + 1)
    score_pos = logp[:, 24, LABEL_OFFSET + a_idx] / tbar
    score_neg = logp[:, 25, LABEL_OFFSET - a_idx] / tbar
    pen = cfg["bar_flat"] * (a_idx > 0) + cfg["bar_per"] * a_idx
    score_pos = score_pos - pen[None, :]
    score_neg = score_neg - pen[None, :]

    best_score = np.full(n, NEG)
    best = np.zeros((n, 4), dtype=int)  # a, b, pos, neg
    slack = np.arange(16)
    for a in range(cap + 1):
        for b in range(cap + 1):
            # dp submatrix pos<=15-a, neg<=15-b; slack per side is
            # 15-a-pos and 15-b-neg.
            sub = dp[:, :16 - a, :16 - b]
            sp = (15 - a - np.arange(16 - a))[:, None]   # (P,1)
            sn = (15 - b - np.arange(16 - b))[None, :]   # (1,Q)
            end = (-cfg["slack_mu"] * (sp + sn)
                   - cfg["slack_quad"] * (sp ** 2 + sn ** 2)
                   - cfg["bar_off_gamma"] * ((a > 0) * (sp > 0)
                                             + (b > 0) * (sn > 0)))
            if cfg["bar_single_obs"]:
                # One signed observation q from strip 24 (strip 25
                # holds its mirror in label space). Net count a-b,
                # matched pairs penalized, flat penalty once.
                bar_score = (logp[:, 24, LABEL_OFFSET + a - b] / tbar
                             - cfg["bar_flat"] * (a + b > 0)
                             - cfg["bar_per"] * (a + b)
                             - cfg["bar_pair_gamma"] * min(a, b))
            else:
                bar_score = score_pos[:, a] + score_neg[:, b]
            tot = sub + end[None] + bar_score[:, None, None]
            if a > 0 and b > 0:
                tot = tot - cfg["both_bar_gamma"]
            flat = tot.reshape(n, -1)
            idx = flat.argmax(axis=1)
            val = flat[np.arange(n), idx]
            better = val > best_score
            if better.any():
                width = 16 - b
                best[better, 0] = a
                best[better, 1] = b
                best[better, 2] = idx[better] // width
                best[better, 3] = idx[better] % width
                best_score = np.where(better, val, best_score)
    counts = np.zeros((n, 28), dtype=int)
    counts[:, :24] = reconstruct_points(choices, best[:, 2], best[:, 3])
    counts[:, 24] = best[:, 0]
    counts[:, 25] = -best[:, 1]
    counts[:, 26] = 15 - best[:, 2] - best[:, 0]
    counts[:, 27] = -(15 - best[:, 3] - best[:, 1])
    return counts[0] if squeeze else counts


def decode_totals_dp_bar(probs_label, config=None):
    """Single-board drop-in for harness decode_totals_dp.

    Returns (counts (28,), chosen prob (28,)) with chosen prob of
    the slack borne-off strips 1.0, matching the harness.
    """
    probs = np.asarray(probs_label, dtype=np.float64)
    counts = decode_batch(probs, config)
    chosen = np.ones(28)
    for s in range(26):
        chosen[s] = probs[s, counts[s] + LABEL_OFFSET]
    return counts, chosen
