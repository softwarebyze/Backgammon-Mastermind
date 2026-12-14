# Board-vision goal: trustworthy import from any backgammon broadcast

Status: active · Branch `feat/board-vision-reliability` (stacked on PR #408) · Updated 2026-12-12

## Mission

Read a backgammon position from a phone photo **or a frame from any tournament
broadcast**, fully offline, accurately enough that the user confirms instead of
corrects. Anchor corpus: the Millerd vs Keisler 2026 LA Players Cup
(`PPu38oxZNaE`) plus 24+ other sources spanning at least 10 board styles, camera
angles, color pairs and venues.

The output is 24 point counts, both bar counts, both borne-off counts and a
consistent color assignment, with a calibrated confidence per element.

## Where we actually are

- v11 per-strip model on the pristine22 real set: 2/22 exact, 78.6% per-point
  (auto corners), 5.27 corrections/board, occupied stacks 58.5%, decline 100%,
  semantics/sign flips on 18 of 22 frames.
- Corners: mean error ~138 px with 8/14 catastrophic on the earlier set.
- The strip MLP has no translation invariance, sees 6×28 pixels per point,
  depends on a hand-tuned bar ratio, and was trained mostly on synthetic data.
- The broader 42-source / 192-frame corpus is **not on this machine and not
  recoverable**; only 22 labeled pristine frames from 5 sources are regenerable
  from committed ids/timestamps. Do not assume it exists.
- Reproduced the frozen pristine22 baseline end-to-end on this machine from the
  committed labels: manual corners 2/22 exact, 80.1% per-point, 4.91
  corrections, 61.4% occupied; auto corners 2/22, 78.4%, 5.32, 58.1%.
- Iteration 1 whole-board reader (synthetic-only training): 0/22 exact, 54.0%
  per-point, 83.3% occupancy, 13.05 corrections on pristine22. A single real
  frame memorizes to 100% in 400 steps, so the blocker is synthetic-to-real
  appearance generalization, not geometry. See
  `scripts/board-vision/reader/RESULTS-reader-iter1.md`.

So the loop is not "one bug away". The model class and the corner pipeline are
the bottleneck, and evaluation discipline has to get stricter, not looser.

## Definition of done

### Product contract

- One import flow: pick image (photo/video frame) → auto-locate board → read →
  show a review with uncertain spots highlighted → user confirms in one tap.
- No mandatory corner taps. Manual corner adjustment remains a fallback.
- Never silently accept an uncertain board: every accepted import is
  correct or the user was shown what to check.
- No image leaves the device. No network inference.
- Deterministic for a given image and model version.

### Measured gates (frozen, held out by source)

Two frozen suites, never used for model/threshold selection:

- `dev` — broad development matrix (many sources, mixed quality).
- `pristine` — clean, hand-verified frames; only for reporting.

| Gate | `dev` | `pristine` | `synthetic-clean` |
|---|---:|---:|---:|
| Per-point count accuracy (24 pts) | ≥ 97% | ≥ 98% | ≥ 99.5% |
| Whole-board exact (24 pts + both bars) | ≥ 75% | ≥ 85% | ≥ 95% |
| Mean corrections/board (L1 incl. bar/off) | ≤ 1.5 | ≤ 1.0 | ≤ 0.3 |
| Occupied-point count accuracy | ≥ 93% | ≥ 95% | — |
| Bar nonzero recall | ≥ 95% | ≥ 95% | — |
| Bar false positives | ≤ 1% | 0 | — |
| Color sign accuracy | ≥ 99% | ≥ 99.5% | — |
| Accepted-and-wrong boards | **0** | **0** | **0** |
| Auto-corner median error (board-width %) | ≤ 1.5% | ≤ 1.0% | — |
| No-manual-corner rate | ≥ 90% | ≥ 95% | — |
| Cold inference (mid-range Android) | ≤ 250 ms | ≤ 250 ms | — |
| Model size shipped | ≤ 5 MB | ≤ 5 MB | — |

"Corrections" = sum of absolute per-point/bar/off differences from truth.
"Accepted-and-wrong" = no decline and at least one wrong element. A decline is
not a failure; a confident wrong answer is.

Corpus coverage gate: ≥ 25 sources, ≥ 10 distinct board styles, ≥ 5 venues,
≥ 2 color pairs per style where they exist. Held-out splits by source *and*
session, never by frame.

## Corpus protocol

- Reproduction unit is `(source_id, timestamp)` + labels, never pixels.
  Committed manifests live under `scripts/board-vision/datasets/`:
  `pristine22.jsonl` (broadcast) and `synth-v1.json` (renderer config/splits).
- `datasets/materialize.py` rebuilds both. Broadcast frames are copyrighted, so
  only ids/timestamps ship in git and frames stay local; synthetic data is
  regenerated from renderer + seeds and may be cached on a private HF dataset.
- One row per candidate frame: `source_id`, `timestamp_s`, `fetch`, `split`,
  `status`, labels, `board_style`/`appearance`, `positive_color`,
  `negative_color`, and a quarantine reason when not usable.
- Labels per frame: 24 point counts (index 0 = point 1) signed by higher-luminance
  set + bar + borne-off, corners (TL TR BR BL) in image pixels,
  `positive_is_lighter`, reviewer, confidence, and a quarantine reason.
- Human reads the physical board only. Never infer from overlays, pip counts,
  clocks, score bugs or the engine. Quarantine when uncertain; never guess.
- `data/board-vision/` is gitignored. Only manifests, specs, scripts and
  aggregate results are committed; never upload broadcast frames anywhere.
- Every app correction is logged locally as a candidate label; it is reviewed
  before it joins a training split. That is the flywheel.
- Freeze a suite by committing its manifest + label hashes (written to
  `dataset.json`). Report the hashes with every metric.

## Architecture thesis

Replace the per-strip MLP with a whole-board model, because the failures are
structural (translation, stacks, geometry), not tuning:

1. **Locate** — learned 4-corner + bar-edge keypoints on a downscaled image,
   refined by line fitting; per-corner confidence; manual fallback.
2. **Rectify** — canonical raster (target 1024×768) with a fixed physical
   layout; no per-board bar search.
3. **Read** — one shared conv trunk over the board, RoI-pooled per point and
   per bar/off region, with count heads (0–15) and color heads
   (light/dark/empty). One forward pass, shared capacity, sees stacks and
   neighbors; translation-invariant by construction.
4. **Constrain** — 15/15 totals, bar priority, borne-off remainder, one global
   color assignment chosen from head confidences.
5. **Calibrate** — per-element uncertainty and a board-level accept/decline
   policy fitted on `dev`, reported on `pristine`.
6. **Fuse** — for video, sample stable frames and combine per-point posteriors;
   discard frames with hands/overlays or motion.

Pretrain on the synthetic generator, fine-tune on real labels, augment with the
transformations broadcasts actually contain (perspective, crop, blur, JPEG,
lighting, overlays, hands). Quantize for shipping.

## Iteration protocol

- One change per iteration. Record commit, model hash, label/manifest hash.
- Model selection and threshold choice on `dev` only. `pristine` is read-only
  reporting. If `pristine` is used to choose anything, it is spent and replaced.
- Publish `RESULTS-<iter>.md`: exact, per-point, occupied, corrections, bar,
  sign, decline, confident-wrong, corner error, latency, per-source breakdown,
  and the failure gallery.
- No metric without the frozen set it came from.
- `pnpm check-all` before any PR update; evidence per `AGENTS.md`.

## Phases

- **P0 — loop runnable.** Fetch + label + eval reproducible on this machine;
  baseline reproduced; `dev`/`pristine` frozen.
- **P1 — corners.** Keypoint model + refinement; hit the corner gate.
- **P2 — reader.** Trunk + per-point heads; beat v11 by a wide margin on `dev`.
- **P3 — constraints.** Totals/bar/off/color consistency and calibration.
- **P4 — integration.** Ship the reader behind a flag, add review flags, update
  Maestro flow and PR evidence.
- **P5 — temporal.** Stable-frame fusion and recording groundwork.

## Non-goals until the reader is trustworthy

- Automatic move recording or dice reading.
- Cloud/VLM inference or any upload.
- Using overlays/pip counts instead of the physical board.
- Tuning thresholds against `pristine` to make a number look better.
