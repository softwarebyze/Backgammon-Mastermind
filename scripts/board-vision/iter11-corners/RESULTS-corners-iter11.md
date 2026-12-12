# Iteration 11 worker: handheld corners and tilted data

No em dashes. Frames local only, never committed. Nothing
pushed, checkpoint and labels untouched, work only in
iter11-corners. Mandatory review retained.

## Recommendation

Keep all iter10 decisions. Quad refinement stays rejected:
on held-out tilted sources it moved mean corner error only
189.2 to 187.8 px, catastrophic count stayed 8/10, within
50 px stayed 2/10, and downstream held-out per-point moved
52.1% to 54.2% on n=2 position frames, which is noise, not
validation. The catastrophic gate stays decline/warn only,
and on the new frames it was decline-only in practice: it
declined 20/20 new frames, including all 15 catastrophic
picks and the 3 good picks under 50 px, with 0 warn and
0 accept. That is safe and confirms the gate as a routing
signal to manual corners for landscape, end-on, and diagonal
boards, not as an acceptance signal. The rect versus quad
gate threshold 0.009 stays unvalidated: manual
nonrectangularity was over threshold on 18/20 new frames,
but the automatic quad estimate was under threshold on
17/20, so the gate mostly chose rectangle regardless of
true tilt. Route landscape, end-on, and diagonal frames to
manual corners by default. Portrait handheld reranker plus
side-snap remains review initialization only.

## Data growth

New corner-labeled frames: 20, each from a distinct source,
split by source at label time before any detector run:
10 dev, 10 held-out. Enlarged corner set is now n=34
(iter10 n=14 development-set plus iter11 n=20). New
position-labeled tilted frames: 4 (2 dev, 2 held-out), so
position-labeled tilted downstream set is now n=7
(old n=3 development-set plus new n=4). Uncertain positions
were quarantined, never guessed; 8 further photos were
reviewed and corner-quarantined, plus YouTube sources
reviewed and rejected for talking heads, screen capture,
cropped boards, empty boards, or overhead review framing
(8nqebHuTmoE, DsZAokE_EYU, vUNg4RuqSJo, EPeWVnhHRP0,
9_GLj49vN-c, 4aYbfw6sZrg, RVYh4tpWS64, Bk5farL7ZdA,
AReGMK9Se0s).

New corner frames by source type: 17 Wikimedia Commons
photos (16 downloaded at 1280 px with per-file license in
the proposed manifest, 1 existing local), 3 YouTube frames
(NU7QtNOe4-g park end-on, sae_cNJI0hg portrait,
ThnLywsTfLE portrait diagonal). By mode: landscape end-on
7, landscape diagonal 7, landscape side-on 4, portrait 2.
Position labels: wiki-293614687 (held-out, midgame, totals
15/15), wiki-board-jpg (held-out, starting position),
wiki-001 (dev, starting position), wiki-49543113023 (dev,
setup as observed, totals 15/15). Corners are grid-overlay
inspection estimates, approx 15 to 40 px. Proposed label
and manifest additions are separate files for coordinator
merge; downloaded frames are in frames-local and must not
be committed.

Split honesty: dev sources are wiki-026-4308596866,
wiki-psf, wiki-001, wiki-49543113023, wiki-etna-13,
wiki-nardy-armenia, wiki-roy-zumberge, wiki-48397852796,
wiki-backgammon12, sae_cNJI0hg. Held-out sources are
wiki-293614687, wiki-board-jpg, wiki-deskohran-2009,
wiki-etna-14, wiki-tawleh-01, wiki-pikiwiki-28934,
wiki-17-10-17, wiki-7433789872, NU7QtNOe4-g, ThnLywsTfLE.
No threshold was tuned on either split in this iteration;
gate thresholds are frozen from iter10 simulation selection
and the rect-quad threshold from iter7. Iter10 numbers are
development-set. New-frame numbers are first evaluation.

## Corner error and catastrophic rate

Mean per-corner error in px, rotation-invariant, median in
parentheses, catastrophic is over 100 px:

| set | n | reranker | refined9 | quad | catastrophic | within 50 |
|---|---|---|---|---|---|---|
| iter11 new | 20 | 221.1 (238.6) | 222.1 (234.2) | 220.1 (237.2) | 15/20 | 3/20 |
| iter11 dev | 10 | 253.1 (258.5) | 254.2 (266.8) | 252.3 (257.6) | 7/10 | 1/10 |
| iter11 held-out | 10 | 189.2 (206.7) | 190.0 (200.1) | 187.8 (206.4) | 8/10 | 2/10 |
| enlarged | 34 | 186.9 (167.3) | 186.9 (168.4) | 186.2 (169.1) | 23/34 | 7/34 |
| portrait all | 10 | 97.8 (82.8) | 97.3 (83.5) | 98.3 (83.3) | 4/10 | 3/10 |
| landscape all | 24 | 224.0 (211.4) | 224.3 (200.1) | 222.8 (209.0) | 19/24 | 4/24 |
| diagonal all | 8 | 319.5 (296.2) | 322.1 (299.0) | 319.7 (295.4) | 8/8 | 0/8 |
| side-on all | 7 | 89.2 (80.8) | 89.4 (76.5) | 86.8 (81.3) | 3/7 | 3/7 |

The new set is harder than iter10 by design: more end-on,
diagonal, small-in-frame, and street boards. The detector
failure is not gradual. Picks are either side-on and near,
or catastrophic. Manual rectangle approximation of the true
quad errs only 27.7 px mean on new frames, so perspective
is worth capturing, but only manual corners capture it.
Side-snap refinement and constrained quad refinement both
stay within about 1 px mean of the reranker on new frames
and do not change the catastrophic count. Reject both as
improvements; keep side-snap only as the existing portrait
initialization because iter9 and iter10 already measured it
there, not because iter11 shows a gain.

## Gate behavior

Frozen iter10 gate, tiers accept, warn, decline:

| set | n | accept | warn | decline | catastrophic declined |
|---|---|---|---|---|---|
| iter11 new | 20 | 0 | 0 | 20 | 15/15 |
| iter11 held-out | 10 | 0 | 0 | 10 | 8/8 |
| enlarged | 34 | 0 | 2 | 32 | 23/23 |

No catastrophic pick was warned or accepted anywhere in
n=34. The cost is total decline on new frames: the 3 good
picks under 50 px (wiki-001 21 px, wiki-board-jpg 45 px,
NU7QtNOe4-g 41 px) were also declined, all for low margin.
Real margin scale on new frames is median about 6 px dev
and 5 px held-out, far under the warn threshold 15. Lowering
the warn margin on these frames would be tuning on the
validation set, so it was not done. If a future iteration
wants a warn tier that fires on real handheld frames, it
must select the threshold on dev sources or simulation and
validate on held-out sources; the dev split here is now
available for that, and the held-out split must stay clean.

## Downstream, frozen v10 plus bar DP

Exact is all 24 points plus both bar. Decline was 7/7 and
confident wrong 0 for every method. Per-point accuracy:

| set | n | manual | manual rect | reranker | refined9 | quad | rect-quad gate |
|---|---|---|---|---|---|---|---|
| tilted all | 7 | 76.2% | 67.9% | 63.7% | 63.1% | 64.3% | 64.9% |
| old tilted dev | 3 | 77.8% | 59.7% | 62.5% | 62.5% | 62.5% | 62.5% |
| new tilted | 4 | 75.0% | 74.0% | 64.6% | 63.5% | 65.6% | 66.7% |
| new dev | 2 | 83.3% | 85.4% | 77.1% | 77.1% | 77.1% | 77.1% |
| new held-out | 2 | 66.7% | 62.5% | 52.1% | 50.0% | 54.2% | 56.3% |

Exact: reranker and refined9 1/7 (wiki-001 starting
position, dev), all other methods 0/7. Mean corrections:
manual 6.29, reranker 9.00, quad 9.00, rect-quad gate 8.86
on n=7. Manual corners beat every automatic method by
about 11 points per-point overall, and by 14.6 points on
held-out new frames. One caution: on wiki-001 the reranker
read exact while manual corners read 21/24, so manual
corner estimates at 15 to 25 px precision are themselves a
noise source downstream. n=7 total and n=2 held-out: treat
method differences under about 5 points as noise. Nothing
here validates quad refinement or the rect-quad gate.

## Adopt or reject

Adopt: the enlarged labeled set and proposed additions,
gate as decline routing to manual corners, mandatory review.
Reject: quad refinement as an improvement, rect-quad gate
threshold change, any margin threshold change, reranker for
landscape, end-on, or diagonal frames. Keep rejected and
decline-only status from iter10, now with held-out evidence
instead of n=14 corner and n=3 downstream.

## Files

- build_corner_labels_iter11.py, corner-labels-iter11.jsonl:
  20 new corner labels plus 8 reviewed quarantines, split
  and provenance per row.
- labels-additions-proposed-iter11.jsonl: 20 rows for
  coordinator merge, 4 labeled and 16 quarantined with
  corners.
- manifest-additions-proposed-iter11.jsonl: 22 rows, source
  and frame provenance with licenses where known.
- fetch_iter11.py: YouTube frame extraction, local only.
- eval_iter11.py, metrics-iter11.json, per-frame-iter11.jsonl,
  eval_iter11.log: enlarged-set evaluation, frozen v10 plus
  bar DP downstream.
- frames-local/: downloaded frames, never committed.
  review/: grid and overlay inspection images.

## Next steps

1. A landscape and diagonal corner detector, or a
   simulation-trained quad scorer, validated on the
   held-out split before adoption. Classical refinement is
   exhausted and the reranker is portrait-only in effect.
2. More position-labeled end-on and diagonal frames; corner
   data grew materially, downstream held-out is still n=2.
3. Margin recalibration on dev sources or simulation only,
   then one held-out check, if a firing warn tier is wanted.
