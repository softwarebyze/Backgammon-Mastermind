# Coordination review, iteration 16: parallel reader track

Scope: read-only inspection via ghapi (credential custom.github2) of the six
parallel commits that landed during iteration 15, plus LOOP.md and
checkpoint.json key fields. Nothing was pushed, merged, or edited outside
this directory.

## Verdict in one paragraph

The parallel work is a separate whole-board reader track, not a change to
candidate v14. It does not contaminate v14, its metrics, or the honesty of
pristine32, all221, or expanded94 as reported for v14, because v14 training
and selection never used it and the pseudo-label sources are disjoint from
the pristine32 sources. The headline 78.2% per-point is on pristine22 with
manual corners, exact 0/22, and it is not an honest held-out number for the
reader track: pseudo-label training frames came from the same 5 sources as
pristine22, the code has no exclusion of pristine22 timestamps, and
pristine22 was evaluated repeatedly to choose between objectives and frame
counts. Treat pristine22 as spent for reader-track selection, keep the
reader isolated, and adopt only pieces (manifest protocol, deterministic
renderer ideas, occlusion labels) after fixing the exclusion and metric
definitions. Do not quote 78.2% next to v14 numbers without the caveats
below.

## Evidence: commits and ancestry

Branch head verified read-only: feat/board-vision-sim-loop at
0a75ebf02f503d57548523dd530de7f84049ae85. Compare
a294a42...0a75ebf is ahead 1, behind 0, merge base a294a42, so the parallel
commits are ancestors of the current PR #408 head, not an orphaned side
branch. Checkpoint.json commits list omits them (it jumps f44a413 to
0a75ebf); that is a bookkeeping gap, not a tree problem.

| commit | message | files |
|---|---|---|
| 6de3f1276184ffe67974fb3be88e6949a00e8741 | chore(vision): ignore python bytecode caches | .gitignore +7 |
| 68cb8e0907947f0b09fb2ebe8d6ce6c30feb9fae | docs(vision): goal spec, reproducible corpus protocol, reader section | docs/board-vision-goal.md +155, scripts/board-vision/README.md +40 |
| 40760fe79c1d1747469e710a8ebd8cc77f42f878 | feat(vision): reproducible dataset manifests, materializer, HF sync, frame fetcher | datasets/ (README, hf_sync.py, materialize.py, pristine22.jsonl, requirements.txt, synth-v1.json), loop/fetch_sections.py |
| aef73df7897ad46b561d59b2a624b586b1698a67 | feat(vision): deterministic broadcast renderer with occlusion labels and validator | synth/render.py +655, synth/validate.py +127 |
| dc3dc9e191eb28e8d2f607a0415e54bbeaea49e2 | feat(vision): whole-board reader, pseudo-label distillation, iteration 1 results | reader/ (RESULTS-reader-iter1.md, dataset.py, eval_real.py, finetune.py, geometry.py, make_pseudo.py, model.py, train.py) |
| a294a42e2a114686baef3f0e3b21f1144fbded34 | docs(vision): record pseudo-label distillation results (78.2% per-point) | reader/RESULTS-reader-iter1.md +37/-6 |

Parent of 6de3f12 is f44a413 (the base merge). All additions except
.gitignore and README appends, consistent with the parent verification.
No iter15 pipeline files, labels, or candidate files were overwritten.

Files read at head 0a75ebf: reader/RESULTS-reader-iter1.md,
reader/make_pseudo.py, reader/finetune.py, reader/eval_real.py,
reader/train.py, reader/dataset.py, reader/model.py, reader/geometry.py,
datasets/pristine22.jsonl, datasets/README.md, datasets/materialize.py,
datasets/hf_sync.py, synth/render.py, loop/fetch_sections.py,
docs/board-vision-goal.md, scripts/board-vision/README.md. Local copies
are under fetched/ in this directory; raw commit JSON is commit-*.json.

## 1. What pseudo-label distillation actually did

Teacher: the iteration 10/11 strip pipeline, not v14. make_pseudo.py loads
sim-prototype-v10/model_v10.npz via inference_v10, warps frames with
iter3-eval warp_frame, and decodes with iter10-bar bar_dp
decode_totals_dp_bar and CANDIDATE_CONFIG. RESULTS calls it the
"iteration-11 teacher (v10 strips + bar-aware totals DP, 80.1% per-point)".
That 80.1% matches checkpoint v10_bardp_pristine22_manual per_point
0.8030, exact 2/22, mean_corrections 4.86, occupied 0.6176.

Student: reader/model.py RegionReader, a PyTorch depthwise-separable trunk
at stride 8 over a canonical 480x360 rectification (reader/geometry.py,
fixed 24 point boxes plus bar, BAR_RATIO 0.08), shared 31-way signed-count
head per point (counts -15..15) and 0..15 bar heads. No totals DP, no
decline rule, no review flags in the reader code.

Training data, in order:

- Synthetic only first: synth/render.py schema-v2 deterministic renderer,
  20,000 train / 1,000 val / 1,000 test per RESULTS (22,000 validated,
  0 bad). reader-v3 synthetic val 90.4% per-point, about 3% exact;
  reader-v2 92.1% per-point, 4.3% exact.
- Pseudo-labeled real frames: make_pseudo.py iterates only over source_ids
  present in datasets/pristine22.jsonl (expected_corners reads that
  manifest), globs local data/board-vision/distill/<source_id>/*.jpg,
  detects corners with iter4-corners, and skips frames with corner score
  below 60 or detected corners more than 150 px (max abs) from the
  pristine22 manual corners for that source. It stores DP counts, remapped
  31-way strip probabilities, and confidence. Broadcast pixels stay local;
  pseudo.jsonl and pseudo-probs.npz are not committed, and no frame list,
  timestamp list, or hash of the distill set is committed.
- finetune.py mixes synthetic batches (cross-entropy) with real batches.
  KL variant: KL to teacher strip probabilities. Hard variant
  (reader-v6-hard): cross-entropy to DP counts with label smoothing 0.1,
  real-weight 1.5, init reader-v4, 3000 steps, lr 7e-5 per the repro
  block. Real bar loss weight 0.25. Augmentation is mild photometric only.
  Every 5th pseudo frame is held out as a teacher-agreement dev split
  (frame-level split, same sources); it measures agreement with the
  teacher, not accuracy against hand labels. Checkpoints are saved to
  local data/board-vision/models/*.pt (gitignored) and overwritten at each
  validation point, so the retained checkpoint is the final step, not a
  dev-selected best.

Real hand labels in training: none loaded. finetune.py docstring says
"Pristine22 is never loaded here" and the code confirms it loads only
synthetic labels and pseudo.jsonl. No pristine32, expanded94, all221, or
other new-source hand labels are used in training. The only real-label use
is evaluation and, in effect, selection (below), plus pristine22 manual
corners and source list used to gate pseudo-frame curation in
make_pseudo.py.

The 78.2% number: RESULTS-reader-iter1.md, iteration 2 table, row
"209 real frames, reader-v6-hard, CE to DP counts, smoothing 0.1":
exact 0/22, per-point 78.2%, occupancy 92.4%, corrections 5.36,
bar 93.2%. The set is pristine22, manual corners, 24 points plus 2 bar
entries. Earlier rows on the same set: reader-v4 (81 frames, KL) 0/22,
72.2%, 85.4%, 6.86, bar 90.9%; reader-v5 (209 frames, KL) 0/22, 73.7%,
85.2%, 6.45, bar 93.2%; synthetic-only reader-v3 0/22, 54.0%, 83.3%,
13.05. Teacher on the same frames: 2/22 exact, 80.1% per-point, 61.4%
occupied, 4.91 corrections. RESULTS itself notes 78.2% is still below the
teacher 80.1% on the same frames. For context from checkpoint.json, v14
on the pristine22 subset (iter14 subsets) was exact 3/22 manual with
per-point about 81.4% and occupied about 64.3%, so the reader is also
below the current candidate on this subset, with exact 0.

Metric definitions differ from the loop pipeline and must not be compared
column by column:

- Occupancy: eval_real.py computes ((pred > 0) == (truth > 0)) over all 24
  points, a sign-match rate. The loop occupied_accuracy is count accuracy
  on occupied points only (teacher 61.4% on pristine22). The reader 92.4%
  and teacher 61.4% are different quantities.
- Corrections: eval_real.py counts wrong points plus wrong bar entries
  (element count), not the L1 sum of absolute count differences that
  docs/board-vision-goal.md defines and the loop reports. Reader 5.36 is
  not comparable to v14 all221 corrections 5.79 or teacher 4.91.
- Bar 93.2% is bar-entry accuracy over non-occluded bar entries
  (41/44 if all 22 frames count both entries).
- Decline and confident-wrong: not stated and not implemented.
  eval_real.py is plain argmax with no decline threshold, no DP, and no
  totals constraint, so decline is 0% by construction and, at exact 0/22,
  every board would be accepted-and-wrong if shipped as-is. This fails the
  loop bar (decline 100%, confident-wrong 0 for v14) and the goal doc
  accepted-and-wrong gate of 0.

Honest or development-set: development-set for the reader track, despite
the RESULTS header "Frozen pristine22 remains the held-out set; nothing
here trained or tuned on it." Three reasons, in increasing severity:

1. Repeated evaluation for decisions. Pristine22 was scored for reader-v1,
   v2, v3, v4, v5, and v6-hard, and the conclusions "Hard DP targets
   clearly beat KL distillation" and the next-step plan were drawn from
   those scores. Choosing the objective and frame count by pristine22
   score is tuning on it by the goal doc's own rule: "If pristine is used
   to choose anything, it is spent and replaced."
2. Same-source training frames. Pseudo frames come only from the 5
   pristine22 sources (VXyb8EFtPTQ, d9osKFbHtVA, lfNwFaHHJJA, tFaiykSfdDc,
   u5WTdp-ocs8). Even if every timestamp differs from the 22 labeled
   frames, the student trained on the same boards, cameras, color pairs,
   and venues it was then scored on. That breaks held-out-by-source, which
   LOOP.md and the goal doc both require. RESULTS says "extra broadcast
   frames" and "unused timestamps", but no committed list proves it.
3. No timestamp exclusion in code. make_pseudo.py globs every jpg under
   distill/<source_id>/ and never excludes the 22 labeled timestamps (or
   the 20 quarantined ones). Direct frame overlap cannot be ruled out
   from committed evidence. This is a risk to flag, not a proven overlap:
   the distill frame list was not committed.

## 2. Effect on v14, metrics, labels, and set honesty

No effect on candidate v14 as reported. V14 (G36e1a10 point head, bar
F2e2a275 frozen, bar DP, tau 0.55) was trained and selected on synthetic
plus expanded94 macro/LOSO before and independently of this track; the
parallel commits add files only and touch no candidate, label, or metric
files. Iteration 15 kept v14 after rejecting all 36 candidates, with
all221 auto exact 21/221, per-point 76.6%, corrections 5.79, occupied
62.4%, decline 100%, confident-wrong 0. Those numbers stand.

Pristine32 honesty: intact. Its 6 sources (F12tRMaLh6w, IwP7BbEWhzA,
NEJlUrEfXFE, RgpswdJGf6E, cjcjOWva6dg, d1bnF87b-co per local labels
iteration 15) are disjoint from the 5 pseudo-label sources, and nothing in
the parallel code loads pristine32. The iter15 first eval of frozen v14
(manual 0/32, 59.5%; auto 0/32, 60.7%) remains an honest check.

All221 and expanded94 honesty for v14: intact, with expanded94 already
labeled development-set. Caveat for future candidates: all221 includes
the pristine22 frames, so any future model trained on these pseudo-labels
(or on pristine22 sources at all) must not be scored on all221 or
pristine22 as if held out. Expanded94 predates the iter11 pristine
sources, so pseudo training does not directly overlap it, but a
pseudo-trained candidate still needs a fresh source-held-out check before
any adoption claim.

Labels: pristine22.jsonl committed in 40760fe is a faithful copy of the
local iter11 pristine labels. Verified read-only against
hidden_files/real-eval-labels.jsonl: all 42 rows (22 labeled, 20
quarantined) match local source and timestamp, and all 22 labeled rows
match points, bar, and manual corners exactly. No label values were
changed. Risks of committing it: (a) hand labels plus corners for an
evaluation set now live in the repo where future training code can load
them by accident or convenience, so the exclusion discipline has to be
enforced in code, not just prose; (b) it publishes source ids, timestamps,
and labels for copyrighted broadcasts, though no pixels, which matches the
goal doc corpus protocol (ids/timestamps plus labels in git, frames local)
and datasets/README.md ("only ids/timestamps + manual labels are
committed", "Do not upload these frames to Hugging Face"). HF sync
(hf_sync.py) uploads only the synthetic folder, private by default, and
says broadcast frames stay local. No evidence any broadcast pixels were
uploaded or committed.

One factual staleness risk in docs/board-vision-goal.md: it says the
broader corpus "is not on this machine and not recoverable" and only 22
labeled pristine frames are regenerable, and it names branch
feat/board-vision-reliability stacked on PR #408. That was a snapshot from
a machine without the loop corpus. Checkpoint reality at iteration 15 is
321 labeled held-out frames, 68 sources, 708 label rows. Anyone following
the goal doc alone would underrate the corpus and might rebuild or
relabel what already exists. The doc also quotes v11 pristine22 numbers
(auto 78.6% per-point, 5.27 corrections, occupied 58.5%) that differ
slightly from checkpoint v10_bardp_pristine22_auto (78.6%, 5.27, 58.5%
occupied; consistent) but frames them as current, which they no longer
are after v13/v14.

Minor reproducibility note: loop/fetch_sections.py extracts at offset
1.0s into a section starting at timestamp t, so materialized pristine
frames are at about t+1s, not exactly t. Labels were made on frames at t.
For static broadcast boards this is usually harmless, but it means the
materializer does not rebuild pixel-identical evaluation frames, and a
hand or checker move inside that second would silently change the frame.

## 3. Compatibility and recommendation: isolate, adopt pieces

Separate track, not compatible as a drop-in. Differences that matter:

- Model and runtime: PyTorch whole-board CNN on 480x360 rectified canvas
  versus the loop strip pipeline with bar head, bar DP, tau margin, review
  flags, and decline policy. No TypeScript port, no on-device story, no
  calibrated confidence, no totals constraint in the reader.
- Geometry contract differs: fixed BAR_RATIO 0.08 and canonical field rect
  in reader/geometry.py versus loop strip geometry and per-source corners.
  Point ordering follows the same convention (point 1 bottom right), and
  labels share the signed-count schema, so data can cross over, but
  geometry constants need validation against loop corner conventions
  before mixing.
- Data layout differs: data/board-vision/{synth,frames,distill,models}
  local tree versus loop hidden_files labels/manifest and
  board-vision-sim-loop data dirs. Reader code also depends on older loop
  artifacts (sim-prototype-v10, iter3-eval, iter10-bar, iter4-corners),
  so it is coupled to iteration 3/4/10 code while bypassing iterations
  12 to 15 improvements (bar F2, tau, v14 themes).
- Checkpoints are local and uncommitted, so the 78.2% result is not
  reproducible from the repo alone; it needs the distill frames, pseudo
  labels, and reader-v4 init, none of which are in git.

Recommendation: isolate the reader as an experiment, do not integrate it
into the candidate path, and adopt three pieces deliberately:

1. Manifest protocol (datasets/): ids/timestamps plus labels, materializer,
   renderer and label hashes in dataset.json, pixels local. Adopt with
   fixes: add explicit train/eval source exclusion lists enforced in code,
   commit the pseudo-frame timestamp list or its hash, and decide whether
   evaluation labels belong in git at all given the accidental-training
   risk. If they stay, name the file as evaluation-only and add a guard
   that training entry points refuse it.
2. Deterministic renderer (synth/render.py, validate.py): seeded,
   schema-v2, occlusion labels for points and bar, wider stack and checker
   randomization. Worth evaluating as an additional synthetic source for
   the strip pipeline or a future whole-board attempt, after a geometry
   and label cross-check against loop conventions. Its synthetic-only
   transfer was poor (54.0% pristine22 per-point), so treat it as
   augmentation diversity, not a realism breakthrough.
3. Pseudo-label idea, corrected: teacher DP counts as hard targets beat KL
   in this one comparison, which is a useful signal. A clean version would
   pseudo-label sources that are disjoint from every evaluation set
   (not pristine22 sources), exclude all labeled/quarantined timestamps in
   code, use the current v14 teacher rather than v10, and select on
   expanded94 macro/LOSO plus synthetic, with pristine sets reserved for
   one-shot honest checks. Until then, reader numbers stay in the reader
   RESULTS file and out of candidate comparisons.

Do not adopt: reader eval metric definitions (fix occupancy and
corrections to loop definitions, add decline/confident-wrong), the
goal doc corpus claims (superseded by checkpoint), or any pristine22-based
selection.

## 4. Draft coordination wording (no em dashes)

Checkpoint note draft, for the coordinator to paste into checkpoint.json
as a new key such as parallel_reader_track_iter16:

"Parallel reader track landed during iter15 as 6 commits 6de3f12 to
a294a42 on feat/board-vision-sim-loop, ancestors of head 0a75ebf, all
additions under docs/ and scripts/board-vision/{datasets,loop,reader,
synth} plus .gitignore and README appends. Whole-board PyTorch reader
plus pseudo-label distillation from v10 teacher on frames from the 5
pristine22 sources only. Headline reader-v6-hard 78.2% per-point is
pristine22 manual corners, exact 0/22, occupancy and corrections defined
differently from loop metrics, no decline or confident-wrong implemented.
Not honest held-out for the reader track: same-source training frames, no
timestamp exclusion in make_pseudo.py, pristine22 used repeatedly for
objective choice, so pristine22 is spent for reader selection. No effect
on v14 or on pristine32/all221/expanded94 honesty as reported for v14.
Future pseudo-trained candidates must not be scored on pristine22 or
all221 as held out. Reader isolated as experiment; adopt manifest
protocol and renderer ideas only with source exclusion enforced in code.
docs/board-vision-goal.md corpus claims are stale versus checkpoint
321 labeled frames, 68 sources."

PR body draft paragraph:

"Coordination note (iteration 16): six parallel commits (6de3f12,
68cb8e0, 40760fe, aef73df, dc3dc9e, a294a42) landed on this branch during
iteration 15 and are ancestors of the current head. They add a separate
whole-board reader experiment (scripts/board-vision/reader), a
deterministic renderer (scripts/board-vision/synth), dataset manifests
including pristine22 labels (scripts/board-vision/datasets), and a goal
spec (docs/board-vision-goal.md). Candidate v14 and its reported metrics
are unchanged: all221 auto exact 21/221, per-point 76.6%, corrections
5.79, occupied 62.4%, decline 100%, confident-wrong 0. The reader result
of 78.2% per-point is on pristine22 with manual corners at exact 0/22,
uses different occupancy and corrections definitions, has no decline
policy, and trained on pseudo-labeled frames from the same 5 sources as
pristine22, so it is a development-set result for that track and is not
comparable to the candidate numbers above. Pristine32, all221, and
expanded94 honesty for v14 is unaffected. The reader stays isolated
pending source-disjoint pseudo-labels, loop-standard metrics, and a
decline policy."

## Open items for the coordinator

- Decide whether pristine22 labels stay in git or move back to
  hidden_files, and add a code-level guard either way.
- Ask the parallel track owner for the distill frame timestamp list to
  close the direct-overlap question; until then keep the risk flagged.
- Correct or annotate docs/board-vision-goal.md corpus and branch claims
  so future workers do not rebuild existing data.
- Add the six parallel SHAs to checkpoint commits list for bookkeeping.
