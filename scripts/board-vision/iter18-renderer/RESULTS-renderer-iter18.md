# Iteration 18 renderer hard themes (track 3, 2026-12-12)

Renderer theme families built from the pristine32 diagnosis
failure modes, qualitatively only. No pristine label, frame, or
per-frame prediction was used for training, tuning, or selection
in this track; theme parameters were tuned only against the
synthetic frozen-v14 error profile below, and the final table
uses fresh theme and board seeds disjoint from the tuning
probes. The sign-ambiguous tan-field black-versus-red glossy
family is deliberately absent and no sign conclusion is drawn
from that source. No push, no merge, no checkpoint, label, or
manifest edits. Frames and the contact sheet are local only and
not committed. Mandatory human review retained. Synthetic
numbers are not real-photo accuracy. No em dashes.

## What was built

Work is confined to iter18-renderer/. The renderer was copied
from iter17-train/sim-prototype-v17 to sim-prototype-v18/
(prototype_v18.py, inference_v18.py) and edited only in the
copy. bar_dp.py was copied from iter17-train for decode parity.

Files created:

- hard_themes_v18.py: theme module a track 1 style training
  loop can import. FAMILY_SPECS, FAMILY_MAKERS,
  make_family_themes, make_hard18_themes, hard18_chunk_plan,
  generate_hard18_dataset, RECOMMENDED_CONFIG.
- config_v18.json: the same recommended config and family
  specs as data.
- sim-prototype-v18/prototype_v18.py: v17 renderer copy plus
  hard18 hooks listed below.
- sim-prototype-v18/inference_v18.py: v17 inference copy.
- bar_dp.py: candidate bar DP copy (single observation,
  gamma 2.0).
- validate_v18.py: frozen-v14 synthetic validation and contact
  sheet renderer.
- metrics-v18-renderer.json: full final validation metrics,
  raw and DP taxonomy, id and auto_jitter, theme statistics.
- contact-sheet-hard18.png: two rendered boards per family,
  local inspection only, not committed.
- RESULTS-renderer-iter18.md: this file.

Import use from a training loop that keeps this layout:

    import hard_themes_v18 as H
    plan = H.hard18_chunk_plan(total_boards=340, seed0=183001)
    for chunk in plan:
        feats, labels, counts = H.P.gen_mix(
            chunk["boards"], chunk["mix"], seed0=chunk["seed0"],
            themes=chunk["themes"], variants=chunk["variants"],
            workers=2, label=chunk["family"])

or H.generate_hard18_dataset(340, seed0, workers=2) for the
whole hard chunk with per-row family tags. A smoke run of the
chunk plan and dataset generator was verified (340-board plan
counts sum to 340; small generated dataset label totals are
15/15 per board).

## Renderer changes in the v18 copy

Palette-only hard themes in v17 did not reproduce the diagnosis
shape. First synthetic probe in this track (hard17-style
palettes, clean/mild) gave occupied-to-empty near 1 to 5
percent of occupied points with sign flips dominant, because
v17 checker materials always draw a half-luminance outline at
full alpha, rings, bevel arcs, a gloss spot, side-wall crescent,
and drop shadow, so a checker matching its point still reads as
a strong disc. The v18 copy adds:

- faint_edge_material with graded severity per board
  (moderate 20 percent, hard 42 percent, extreme 38 percent):
  matte face, no inner design or speckle, weak or no rings,
  bevel, and gloss, faint outline scale and outline alpha, and
  translucent face alpha at hard and extreme grades. The
  negative set is one severity step fainter than the positive
  set in the dark, cast, dim, and low-stack families; the
  positive set is one step fainter in cream-on-cream.
- draw_checker honors outline_alpha, gloss_radius_frac, and
  gloss_offset_frac material keys.
- hard18_* style modes in sample_style: mild geometry plus
  residual manual-corner and board-geometry error (corner,
  translation, rotation, pitch, block offsets, base insets),
  smaller diameter, overlapping stack spacing, weak drop
  shadow and stack shade, broadcast overlay at training rates,
  extra noise, and family lighting or resolution overrides.
  These modes work through make_dataset and gen_mix, so a
  training chunk needs no custom render loop.
- Targeted cast shadow: style cast_target places one generic
  diagonal shadow band to cover most checker centers of the
  target sign and as few of the other sign as a half-plane
  allows. No checker-shaped halo, so no label-shaped cue.
  Training style hard18_cast_either mirrors the target to the
  positive set on 25 percent of boards.
- Glossy specular: hard18_gloss gives the negative set a large
  bright specular spot and strong bevel; hard18_gloss_either
  mirrors gloss to the positive set on 25 percent of training
  boards.
- Low-stack position sampler sample_position_low (heights
  mostly 1 and 2, occasional taller stack, 15 per side),
  selected by style position_mode.
- Low-resolution source simulation at the end of render_board:
  extra noise, blur, downscale to a small source frame,
  upscale back to canonical size, then JPEG at a per-board
  quality. Global dimming alone is mostly undone by per-board
  feature standardization in extract_features, so resolution
  and quantization loss are modeled explicitly.

## Families

Positive is always the higher-luminance set by construction
before renderer per-color jitter. Shares are of the hard18
chunk, not of total training rows.

| Family | Share | Palette and style |
| --- | ---: | --- |
| dark_red_on_dark | 0.20 | Dark or red negative close to both dark point colors on a dark red-brown or navy field; cream, red, or white positive. Faint negative, downscale, blur, JPEG. |
| hue_close_lum | 0.12 | Dark pair separated mainly by hue, luminance gap about 2 to 16 (mean 9.3 in final themes), charcoal field, red and cream points. Neutral positive versus maroon negative majority, reversed, other-hue, and mid-luminance subvariants. |
| cream_on_cream | 0.12 | Cream positive on cream field and points; majority both sets light, minority muted red-brown negative. Faint positive, downscale, blur. |
| glossy_maroon | 0.08 | Maroon negative with strong specular spot and bevel; cream positive majority, matte black positive minority at a small luminance gap. |
| low_contrast_low_stacks | 0.18 | Muted mid-luminance palette, both sets close to field and points, small diameter, heights mostly 1 and 2. |
| cast_shadow_neg | 0.14 | Cream or white positive, red or dark negative, diagonal cast band over most negative centers, strength 0.55 to 0.82. |
| dim_lowres_jpeg | 0.16 | Dim saturated broadcast palette, downscale to 22 to 60 percent by severity, blur, noise, JPEG quality 16 to 58 by severity. |
| combined_hard | 0.00 | Seven hard palettes pooled; style randomly pairs low stacks, cast band, downscale, and gloss. Held-out synthetic stress set first. |
| control | 0.00 | Classic plus real-board palettes, mild style. Baseline only. |

## Validation protocol

Frozen v14 point head G36e1a10
(iter14-train/model_v14_candidateG36e1a10.npz) plus bar head
F2e2a275, verified byte-equal per array against
iter12-bar/model_bar_F2e2a275.npz in the validation run.
Temperature 1.12, candidate bar DP gamma 2.0, decline
threshold 0.6. Taxonomy is on the 24 points after DP decode,
matching the diagnosis taxonomy; raw argmax taxonomy is in the
metrics JSON. Final run: 160 boards per family, 48 themes per
family, theme seed 182001, board seed 1829000, variants id
(manual-like, primary table) and auto_jitter (same boards
warped by measured auto-corner affine, secondary). Tuning
probes used theme seed 181001 and board seed 1819000 at 64 to
96 boards per family and are not the reported table.

## Per-theme synthetic v14 error table (id, DP decode)

Rates: o2e, flip, and wrong-height are shares of occupied
points. h1 and h2 are exact-count accuracy at that height.
Decline is 100 percent on every hard family and confident
wrong is 0 in every synthetic cell; control decline is 96.9
percent with confident wrong 0.

| Family | Per-point | Empty | Occupied | Positive | Negative | o2e | Flip | Wrong height | h1 | h2 | Exact24 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| control | 95.6% | 98.4% | 92.8% | 94.6% | 91.1% | 1.5% | 4.1% | 1.5% | 91.0% | 94.3% | 57.5% |
| dark_red_on_dark | 81.8% | 92.6% | 71.8% | 86.6% | 57.2% | 18.5% | 5.1% | 4.6% | 75.1% | 72.3% | 10.6% |
| hue_close_lum | 66.6% | 95.7% | 39.6% | 24.4% | 54.5% | 12.9% | 44.1% | 3.4% | 42.4% | 39.9% | 1.9% |
| cream_on_cream | 70.2% | 97.4% | 45.6% | 45.5% | 45.7% | 36.3% | 11.2% | 7.0% | 50.0% | 42.9% | 1.3% |
| glossy_maroon | 77.4% | 94.8% | 60.4% | 66.7% | 54.3% | 10.4% | 24.7% | 4.5% | 64.1% | 58.5% | 5.6% |
| low_contrast_low_stacks | 74.3% | 94.0% | 66.2% | 81.1% | 51.4% | 14.8% | 13.6% | 5.4% | 68.2% | 66.3% | 10.6% |
| cast_shadow_neg | 76.5% | 97.0% | 56.4% | 79.1% | 35.5% | 24.9% | 12.8% | 5.9% | 56.6% | 54.8% | 3.7% |
| dim_lowres_jpeg | 75.7% | 94.7% | 57.8% | 64.0% | 51.6% | 27.4% | 6.8% | 8.0% | 62.0% | 54.2% | 6.9% |
| combined_hard | 70.2% | 93.9% | 55.6% | 57.6% | 53.6% | 21.3% | 17.0% | 6.1% | 57.5% | 55.0% | 5.6% |
| pooled hard7 | 74.6% | 95.2% | 57.3% | 64.6% | 50.1% | 20.5% | 16.7% | 5.5% | 60.1% | 57.3% | 5.8% |
| pooled hard7 share-weighted | 75.2% | 94.9% | 58.5% | 67.0% | 50.3% | 21.0% | 15.0% | n/a | n/a | n/a | n/a |
| pooled hard7 auto_jitter | 70.1% | 93.1% | 50.6% | 57.1% | 44.2% | 23.3% | 17.8% | 8.3% | 54.9% | 49.6% | 3.6% |

Raw argmax pooled hard7 id, for reference: occupied 55.7
percent, positive 66.3, negative 45.1, occupied-to-empty 17.4
percent of occupied, flips 21.5. The totals DP moves some
empty and flipped reads back to the correct sign, which is why
the DP table has occupied-to-empty above flips while raw does
not. The DP table is the diagnosis-comparable one; the full
raw table is in the metrics JSON.

## Comparison to the diagnosis profile

Diagnosis, pristine32 manual, diagnosis only: per-point 59.5
percent, empty 91.1, occupied 26.2, positive 38.0, negative
13.7, occupied-to-empty 42.0 percent of occupied, sign flips
21.4, same-sign wrong height 10.4, h1 17.4, h2 31.8.

Directionally reproduced in synthetic v14 errors:

- Occupied far below empty in every hard family (occupied
  39.6 to 71.8 percent against empty 92.6 to 97.4), and far
  below the synthetic control occupied 92.8 percent.
- Occupied-to-empty is the dominant occupied error pooled
  (20.5 percent against flips 16.7 and wrong height 5.5) and
  in dark_red_on_dark, cream_on_cream, low_contrast_low_stacks,
  cast_shadow_neg, dim_lowres_jpeg, and combined_hard.
- Negative much weaker than positive pooled (50.1 against
  64.6; share-weighted 50.3 against 67.0) and in dark, gloss,
  low-stack, cast, and dim families. Cast shadow over the
  negative set is the strongest sign asymmetry (negative 35.5
  against positive 79.1).
- Sign flips dominate exactly where the diagnosis says they
  should: hue_close_lum flips 44.1 percent of occupied
  (Cyprus-like hue-only separation) and glossy_maroon flips
  24.7 percent. In hue_close_lum the positive set is the weak
  one (24.4 against negative 54.5), because a dark positive
  set reads as canonical negative; that is the Cyprus
  mechanism, not the pooled diagnosis asymmetry, and it is why
  hue and gloss shares are capped at 0.12 and 0.08.
- Cream-on-cream weakens both sets equally (45.5 positive,
  45.7 negative) with occupied-to-empty 36.3 percent, the
  largest vanishing rate of any family.
- Low stacks are weak in absolute terms (low-stack family h1
  68.2 and h2 66.3 percent against control h1 91.0 and h2
  94.3), and auto_jitter worsens every family, pooled
  occupied 57.3 to 50.6 percent, as corner error compounds
  low contrast.

Not reproduced in magnitude, stated plainly: synthetic
occupied accuracy (57.3 pooled) is far above the diagnosis
26.2 percent, occupied-to-empty (20.5) is about half the
diagnosis 42.0, and per-point accuracy (74.6) is far above
59.5. The synthetic boards are still easier than the real
hard sources. Pushing severity further would mostly mean
near-invisible translucent checkers, which stops being a
learnable training signal and stops looking like opaque real
checkers. The height profile also differs: synthetic h1 is
slightly easier than h2 and h3 (60.1, 57.3, 52.0 pooled)
because overlapping faint stacks undercount, while the
diagnosis has h1 and h2 vanishing and taller stacks more
visible. Height emphasis in training should not be relaxed on
the basis of this synthetic height shape.

Tuning log, synthetic profile only: probe 1 (palette and mild
faint materials) pooled occupied 76.2, positive 74.9,
negative 77.4, occupied-to-empty 2.8, flips 19.8, the wrong
shape. Probe 2 (faint outline alpha, background-matched
palettes, stronger downscale) pooled occupied-to-empty 5.4,
flips 21.8. Probe 3 (matte materials, asymmetric severity,
hue and gloss share cuts) pooled occupied 65.3, positive 68.7,
negative 62.0, occupied-to-empty 11.9, flips 18.6. Probe 4
(lower alpha, residual registration, overlay, negative one
step fainter) pooled occupied 55.2, positive 60.7, negative
49.8, occupied-to-empty 19.8, flips 18.6. Final fresh-seed
table above confirms the direction at 160 boards per family.

## Recommended mix for track 1 training

Cap hard18 at 15 to 18 percent of total rows as one
auto_jitter hard chunk replacing the v17 hard17 chunk, not
added on top of every v17 chunk. Iterations 15 to 17 traded
exact boards for sub-bar gains, so exact protection matters
more than hard share. Example 2000-row plan: main id plus
auto_jitter 1500 rows, hard18 auto_jitter 340 rows,
shadow_mild auto_jitter 80, tall auto_jitter 80. Family counts
inside the 340: dark_red_on_dark 68, hue_close_lum 41,
cream_on_cream 41, glossy_maroon 27,
low_contrast_low_stacks 61, cast_shadow_neg 48,
dim_lowres_jpeg 54. Per-family train mixes are in
FAMILY_SPECS and config_v18.json (clean, train, and dim
slices with the family style mode; cast and gloss use the
either training modes with 25 percent mirrored targets).

Guardrails for adoption, unchanged in spirit from v17: keep
teacher-exact replay and small alpha blending, reject on exact
loss even if hard18 synthetic occupied rises, keep decline and
mandatory review, and use combined_hard plus fresh-seed family
themes as held-out synthetic stress sets. Train and held-out
synthetic theme seeds must be disjoint, and board seeds
disjoint from both. No pristine cell is spent by this design.

## Renderer gaps, honestly

- Extreme severity uses translucent face alpha (105 to 168)
  to make checkers vanish. Real checkers are opaque; the
  translucency is a proxy for matte color matching plus low
  resolution, and at the extreme grade boards look ghosted on
  the contact sheet. It is a minority grade inside a minority
  chunk, but a model could learn translucency cues that real
  boards do not have. Watch empty-to-occupied on held-out
  synthetic and development sets if this chunk is trained on.
- Global dimming and contrast compression are largely undone
  by per-board feature standardization. The dim family works
  through downscale, blur, noise, and JPEG quantization, not
  through brightness. A renderer that only dims will not
  reproduce the dim-source failure.
- Cast shadow placement is conditioned on negative checker
  centers. The band shape is generic, but placement correlates
  with sign; the 25 percent mirrored training mode is the
  mitigation, and validation here is the pure negative-target
  profile, so training-time asymmetry will be weaker.
- Gloss is a white ellipse specular spot, not a BRDF. It
  reproduces sign flips directionally but not real glossy
  maroon highlights, reflections of the room, or saturation
  clipping.
- Downscale is bilinear with JPEG after upscale. Real 480p
  sources add codec blocking, chroma subsampling before
  rectification, motion blur, and deinterlacing artifacts that
  are not modeled.
- Hue pairs with a luminance gap under about 10 can have their
  rendered luminance order inverted by the renderer per-color
  jitter of plus or minus 8. Label sign follows theme
  construction, so a minority of hue boards teach hue over
  luminance. That matches the Cyprus ambiguity qualitatively
  but is not a verified physical ordering.
- No dedicated hand, dice, cube, clock, or tray occlusion
  family; the train slice and overlay randomization cover
  occlusion only incidentally, and the synthetic hand is
  crude. Occlusion-driven occupied-to-empty is under-modeled.
- Stack height shape mismatch noted above: synthetic tall
  faint stacks undercount more than low stacks vanish,
  opposite to the diagnosis height pattern.
- Point triangle length, checker diameter ratio, and stack
  spacing are randomized but still synthetic-regular. Real
  board geometry variation beyond the residual registration
  ranges here is a plausible remaining cause of the magnitude
  gap to the diagnosis, and this track does not claim to have
  closed it.

## Bottom line

Seven hard families plus combined stress and control are
ready to import, with a capped mixing recommendation. Frozen
v14 on fresh synthetic seeds shows the diagnosis direction:
negative weaker than positive, occupied-to-empty dominant
pooled and in five of seven families, flips dominant in the
hue and gloss families, cream vanishing both ways, and cast
shadow producing the strongest negative collapse. Magnitude
remains well short of the real hard-source profile, so this
is a training-data lever to test under v17-style guardrails,
not evidence of real-photo improvement. Mandatory review
retained; decline is 100 percent on every hard synthetic
family.
