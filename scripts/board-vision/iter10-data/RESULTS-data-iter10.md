# Iteration 10 data and sign confirmation results

Worker 4, 2026-12-12. Canonical files were not edited. This folder
contains proposed patch files for the coordinator to merge:
`labels-patch-proposed-iter10.jsonl` (33 rows: 2 Africa replacement
rows, 13 new labeled, 18 new quarantined) and
`manifest-additions-iter10.jsonl` (36 rows: 4 new sources, 31 new
frames, 1 qmzJObOuKb4 source correction). Downloaded frames are
local only in `~/workspace/board-vision-sim-loop/data/<source_id>/`,
never committed. Mandatory Board/Photo review retained. No em
dashes in these outputs.

## Africa Open sign flag: refuted, correction proposed

The iter9 Africa labels are sign inverted. Two Africa Open sources
exist with opposite positive assignments, both claiming
`positive_is_lighter: true`:

- `d6rmNTK5zH8` (iter2, Undefeated Final, labeled 7200s and
  10800s): green positive, orange negative. Correct.
- `qmzJObOuKb4` (iter9, Grand Final, labeled 7200s and 9000s,
  quarantined 3600s, 10800s, 14400s, 16200s): orange positive,
  green negative. Wrong.

Visual evidence: both streams show the same burgundy board with
red and cream points, bright mint green translucent checkers, and
darker amber orange translucent checkers. The orange checkers have
bright specular highlights but a much darker body; the green
checkers are visibly lighter overall.

Measured evidence (`africa_sign_check.py`,
`africa-sign-evidence.json`): hue segmentation inside the labeled
inner field rect (green hue 90 to 190 degrees, orange hue 5 to 55
degrees, saturation above 0.35, HSV value above 0.25), Rec709
luminance Y on a 0 to 255 scale, plus per-component medians for
connected components of at least 800 px.

| Source and frame | Labeled positive | Green median Y709 | Green median RGB | Orange median Y709 | Orange median RGB | Green minus orange |
|---|---|---:|---|---:|---|---:|
| d6rmNTK5zH8 7200s | green | 168.1 | 74,197,161 | 110.4 | 159,101,62 | +57.7 |
| d6rmNTK5zH8 10800s | green | 164.0 | 71,193,155 | 104.1 | 152,94,58 | +59.9 |
| qmzJObOuKb4 7200s | orange | 158.5 | 71,186,148 | 92.7 | 146,78,55 | +65.8 |
| qmzJObOuKb4 9000s | orange | 158.2 | 70,185,148 | 95.0 | 149,79,57 | +63.2 |

Per-component median of medians agreed: green about 154.9 to
167.8, orange about 96.6 to 111.2 across the four frames. Green
is the lighter set by roughly 58 to 66 Y709 points. The iter9
claim of orange lighter by about 5 points was a bad small sample,
presumably a specular highlight or a non-checker pixel.

Proposed correction, in `labels-patch-proposed-iter10.jsonl` as
full replacement rows marked `sign_correction_iter10` with action
replace: for both qmzJObOuKb4 labeled rows, flip every point
sign, set `positive_color: green`, `negative_color: orange`, keep
`positive_is_lighter: true`, and swap bar and borne off sides
(both are 0 and 0, so no values change). Corners are unchanged:
[[663,95],[1668,95],[1668,990],[663,990]]. A matching
`source_correction` row in the manifest additions replaces the
iter9 source notes sign claim. Count impact: none, still 2
labeled frames from this source.

Consequence for iter9 metrics: the pristine14 Africa cells and
any pooled metric including qmzJObOuKb4 were computed with
inverted sign under the `positive_is_lighter` harness path. The
iter9 Africa numbers (per-point 68.8 percent, exact 0/2, mean
corrections 7.50) are invalid as model scores, because occupied
points were systematically sign inverted while empty points were
unaffected. This worker did not rerun a model on qmzJObOuKb4. If
the coordinator reruns it after merging the correction, that is a
corrected re-evaluation, not a first evaluation, and pooled
pristine14 and all157 numbers should be restated.

Harness note: `iter3-eval/eval_real.py` has a hard coded
LIGHT_POSITIVE color set that would return sign -1 for an orange
positive row, while iter9 eval overrides sign from
`positive_is_lighter`. After the correction, qmzJObOuKb4 is green
positive like d6rmNTK5zH8 and both paths agree. All 157 canonical
labeled rows currently claim `positive_is_lighter: true`;
qmzJObOuKb4 was the only orange and green pair with orange
positive.

## New pristine sources

Four new sources, none in the canonical manifest (asserted in
`build_additions.py` against the 50 manifest source IDs). Same
appearance sources were avoided: no second UBC Prague day, no
additional California, Monte Carlo, or Africa streams. Labels
were counted stack by stack from the physical board only; digital
insets, analysis panels, move lists, clocks, and pip counts were
not used. Every labeled row reconciles 15 and 15 including bar
and borne off (asserted). Positive is the higher luminance set in
every row, verified by luminance sampling before labeling was
frozen, following the Africa lesson. Corners are inner playing
field corners per source from gradient projection peaks, bar
spine and rect center agreement, and canonical tick grid overlays
in `overlays/`, approximate within roughly 5 to 15 px. No corner
refits to existing sources are proposed in this iteration.

| Source | Appearance, positive first | Labeled | Quarantined | Failed extractions |
|---|---|---:|---:|---:|
| XQmuMnjjR90 Arabian Grand Prix 2025 final, Mochy Backgammon, 4029s | pale pink field, red and navy points, white pearl vs light blue marbled, white Y709 about 190-223 vs blue about 118-155, corners [[360,180],[1180,180],[1180,978],[360,978]] | 4 (600, 1200, 1800, 2400s) | 2 (3000, 3600s, arm occlusion) | 0 |
| ZkEgDExAYUs 22nd Cyprus Open final, FM Backgammon Organization, 5586s | tan wooden field and points, yellow translucent vs black with silver rims, yellow Y709 about 133-136 vs black about 56, corners [[293,185],[1067,185],[1067,855],[293,855]] | 4 (900, 1800, 3600, 4500s) | 2 (2850, 5100s, hands mid move) | 1 (2700s ffmpeg exit 8, replaced by 2850s) |
| qqtPfwSsb0c Belgrade Open Final Day 3, Backgammon Belgrade, 6316s | cream field, grey and tan points, grey metal vs brown with silver rims, grey Y709 median 100.4 and 103.6 vs brown 95.7 and 95.1 per-checker on all 30 checkers in two frames, ranges overlap, close pair flag, corners [[365,195],[1095,195],[1095,885],[365,885]] | 4 (1800, 2400, 4800, 5400s) | 4 (900s title card, 2700s hand plus uncertain totals, 3750 and 4500s arm occlusion) | 1 (3600s ffmpeg exit 8, replaced by 3750s) |
| iNxNg_PUlDU Backgammon Festival Aachen Final Day, Backgammon Festival, 25972s | black field, cream and copper points, cream vs black marbled, cream Y709 about 219-243 vs black about 67, corners [[650,215],[1445,215],[1445,880],[650,880]] for the standard framing | 1 (23400s) | 10 (3600, 10800, 12600, 14400s occlusion; 7200s digital XG segment; 9000, 16200, 18000s cathedral break cards; 19800s different zoomed framing cropped at right and bottom; 21600s overlapping stack count uncertain by one) | 0 |
| Total | 4 new sources | 13 | 18 | 2 |

Bar coverage in the new labeled set: nonzero bar on 5 of 13
frames (Arabian 1200s white 1, Cyprus 900s yellow 1, Cyprus
4500s black 1, Belgrade 2400s grey 1, Aachen 23400s cream 1).
Borne off inferred by remainder on 2 frames with bar empty and
visible (Arabian 1800s 8 and 8, Cyprus 3600s black 2).

Projected totals if the coordinator merges both patch files:
labeled 157 + 13 = 170 frames, labeled sources 33 + 4 = 37,
quarantined 176 + 18 = 194. These are projections until merged;
canonical files still hold 157 labeled, 33 labeled sources, 176
quarantined, plus 1 label row without status.

## First evaluation, frozen v9, pristine13

Labels and corners were frozen in `build_additions.py` before any
model run. Frozen v9 only (`iter9-train/model_v9.npz`, md5
5a6da1a002f4b1731416889b7a582756, inference from
`iter9-train/sim-prototype-v9/inference_v9.py`), totals DP,
decline 0.6, sign from `positive_is_lighter` (all true and
verified). Exact means all 24 points plus both bar counts.
Script `eval_pristine13.py`, metrics `metrics-v9-pristine13.json`,
per-frame predictions `per-frame-v9-manual-pristine13.jsonl` and
`per-frame-v9-auto-pristine13.jsonl`, auto corners
`auto-corners-pristine-iter10.json`. No tuning on these frames
was done or should be done on the basis of this run; they are now
first-evaluated held-out frames, not pristine for future
selection claims.

| Corners | Exact | Per-point | Mean corrections | Decline | Confident wrong | Empty acc | Occupied acc | Sign flips | Bar nonzero |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| manual | 1/13 | 70.2% | 7.62 | 100% | 0 | 95.3% | 46.9% | 59 of 162 occupied | 2/5 |
| auto | 0/13 | 64.7% | 8.77 | 100% | 0 | 87.3% | 43.8% | 53 of 162 occupied | 3/5 |

Per source, manual corners: Cyprus ZkEgDExAYUs 4 frames, exact
1/4, per-point 94.8 percent, corrections 2.00, bar nonzero 0/2.
Aachen iNxNg_PUlDU 1 frame, exact 0/1, per-point 87.5 percent,
corrections 3.00, bar nonzero 1/1. Arabian XQmuMnjjR90 4 frames,
exact 0/4, per-point 67.7 percent, corrections 8.25, bar nonzero
1/1. Belgrade qqtPfwSsb0c 4 frames, exact 0/4, per-point 43.8
percent, corrections 13.75, bar nonzero 0/1. Auto corners per
source are in the metrics file; Aachen auto corners are poor
(per-point 45.8 percent on its single frame) while Arabian auto
slightly beats manual, so corner detection variance is large on
these new appearances.

Reading, without tuning: decline fired on every frame and there
were zero confident wrong, so the review gate held. The weak
cells are sign assignment on new color pairs: Belgrade grey vs
brown is a close luminance pair (median gap under 9 Y709 points,
overlapping ranges) and the model appears to read brown as the
lighter set, producing mass sign flips; Arabian white pearl vs
light blue on a pale pink field is also weak. Cyprus yellow vs
black on wood is strong. These frames must not be used for
training, tuning, or selection until the coordinator decides
their held-out status is spent.

## Files

- `RESULTS-data-iter10.md` (this file)
- `labels-patch-proposed-iter10.jsonl` (33 rows)
- `manifest-additions-iter10.jsonl` (36 rows)
- `build_additions.py` (label freeze, totals and manifest
  assertions, patch generation)
- `africa_sign_check.py`, `africa-sign-evidence.json`
- `fetch.py` (yt-dlp 2 second sections at height at most 1080,
  ffmpeg frame at +1s, frames local only)
- `make_crops.py`, `overlays/` (tick grid board crops, local
  working files)
- `eval_pristine13.py`, `metrics-v9-pristine13.json`,
  `per-frame-v9-manual-pristine13.jsonl`,
  `per-frame-v9-auto-pristine13.jsonl`,
  `auto-corners-pristine-iter10.json`

## Coordinator decisions needed

1. Merge the Africa correction first, then restate iter9
   pristine14 and pooled metrics as corrected re-evaluations.
   Do not use qmzJObOuKb4 for training until the correction is
   merged.
2. Merge or reject the 13 labeled and 18 quarantined new rows
   and the 4 new manifest sources. Belgrade grey positive is
   measured but close; the close pair flag is in the source
   notes and label notes if the coordinator wants a second
   visual check before training use.
3. Decide held-out status for pristine13 after this first
   evaluation. Recommendation: keep held out, do not train or
   tune on them, use future pristine sources for the next first
   evaluation.
4. Aachen iNxNg_PUlDU is a low yield source (1 labeled of 11
   extracted) with digital segments, break cards, and a second
   zoomed framing; more timestamps would need framing checks
   per segment.
