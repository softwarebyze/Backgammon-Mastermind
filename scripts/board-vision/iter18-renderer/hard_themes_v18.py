#!/usr/bin/env python3
"""Iteration 18 hard renderer theme families.

Qualitative failure-mode matching from the pristine32 diagnosis
(diagnosis only; no pristine label, frame, or per-frame prediction
is used here, and no parameter was fit to pristine labels).
Diagnosis profile being matched directionally: occupied accuracy
far below empty, occupied-to-empty the dominant occupied error,
sign flips second, negative (darker or red) occupied much weaker
than positive, low stacks vanish, and a hue-only separated dark
pair flips sign. The sign-ambiguous tan-field black-versus-red
glossy family is deliberately absent, and no sign conclusion is
drawn from that source.

A family is a palette maker plus a renderer style mode in
sim-prototype-v18/prototype_v18.py (faint-edge materials, graded
severity, and family lighting or resolution hooks). Palettes alone
were not enough in v17: strong outlines, rings, bevels, gloss, and
drop shadows kept matching-color checkers readable as discs, so
synthetic errors were mostly sign flips with occupied-to-empty
near zero, the opposite shape from the diagnosis. The v18 style
modes grade edge visibility down (moderate, hard, extreme) so a
minority of boards sit near the visibility floor while most stay
learnable.

Theme tuple format matches the v17 renderer exactly:
(field, point_a, point_b, frame, positive_checker,
negative_checker, table), positive always the higher-luminance
set by construction before the renderer per-color jitter.

Training use (track 1 style): import this module, call
hard18_chunk_plan(total_boards, seed0) and feed each chunk to
prototype_v18.gen_mix, or call generate_hard18_dataset for the
whole hard chunk. Keep the hard18 share capped (see
RECOMMENDED_CONFIG): iterations 15 to 17 traded exact boards for
sub-bar gains, so this is a minority hard chunk with teacher
replay and exact guardrails, not a main-mix replacement.
Mandatory human review is retained in the product flow.
Synthetic numbers are not real-photo accuracy. No em dashes.
"""
import colorsys
import math
import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_PROTO_DIR = os.path.join(_HERE, "sim-prototype-v18")
if _PROTO_DIR not in sys.path:
    sys.path.insert(0, _PROTO_DIR)
import prototype_v18 as P  # noqa: E402


def luminance(color):
    return 0.299 * color[0] + 0.587 * color[1] + 0.114 * color[2]


def _hsv(hue, sat, val):
    r, g, b = colorsys.hsv_to_rgb(hue % 1.0, float(np.clip(sat, 0, 1)),
                                  float(np.clip(val, 0, 1)))
    return (int(round(255 * r)), int(round(255 * g)),
            int(round(255 * b)))


def _color_lum(rng, hue, sat, lum_target):
    """HSV color at a target Rec.601 luminance (bisection on value)."""
    lo, hi = 0.0, 1.0
    for _ in range(28):
        mid = 0.5 * (lo + hi)
        if luminance(_hsv(hue, sat, mid)) < lum_target:
            lo = mid
        else:
            hi = mid
    return _hsv(hue, sat, 0.5 * (lo + hi))


def _lum_color(rng, hue_range, sat_range, lum_range):
    return _color_lum(rng, float(rng.uniform(*hue_range)),
                      float(rng.uniform(*sat_range)),
                      float(rng.uniform(*lum_range)))


def _frame_table(rng, frame_lum=(18, 55), table_lum=(30, 85)):
    frame = _lum_color(rng, (0.03, 0.12), (0.05, 0.45), frame_lum)
    table = _lum_color(rng, (0.03, 0.14), (0.05, 0.40), table_lum)
    return frame, table


def _finish(rng, field, pa, pb, pos, neg, frame_lum=(18, 55),
            table_lum=(30, 85)):
    if luminance(pos) <= luminance(neg):
        pos, neg = neg, pos
    if rng.random() < 0.5:
        pa, pb = pb, pa
    frame, table = _frame_table(rng, frame_lum, table_lum)
    return (field, pa, pb, frame, pos, neg, table)


# ------------------------------------------------------------------
# Family palette makers. Each returns a list of theme tuples.
# ------------------------------------------------------------------

def make_dark_red_on_dark_themes(n, seed):
    """Dark or red negative checkers on dark points and field.

    The negative set sits close in color to both point colors, so
    it vanishes on either point, while the positive set stays
    visible. One subvariant puts a red positive on dark red points
    too, so red stacks of either sign can read as empty.
    """
    rng = np.random.default_rng(seed)
    themes = []
    for _ in range(n):
        r = rng.random()
        if r < 0.45:
            field = _lum_color(rng, (-0.02, 0.09), (0.10, 0.50),
                               (18, 42))
            pa = _lum_color(rng, (-0.02, 0.03), (0.45, 0.85),
                            (24, 46))
            pb = _lum_color(rng, (0.0, 0.65), (0.0, 0.30), (14, 34))
            pos = _lum_color(rng, (0.08, 0.14), (0.08, 0.32),
                             (205, 242))
            neg = _lum_color(rng, (-0.02, 0.03), (0.50, 0.90),
                             (26, 48))
        elif r < 0.80:
            field = _lum_color(rng, (-0.02, 0.10), (0.08, 0.45),
                               (16, 40))
            pa = _lum_color(rng, (-0.02, 0.03), (0.45, 0.85),
                            (28, 54))
            pb = _lum_color(rng, (0.0, 0.65), (0.0, 0.30), (12, 32))
            pos = _lum_color(rng, (-0.02, 0.03), (0.55, 0.92),
                             (56, 90))
            neg = _lum_color(rng, (0.0, 0.12), (0.0, 0.35), (12, 32))
        else:
            field = _lum_color(rng, (0.58, 0.68), (0.30, 0.70),
                               (12, 32))
            pa = _lum_color(rng, (0.58, 0.68), (0.35, 0.75),
                            (18, 42))
            pb = _lum_color(rng, (0.0, 0.65), (0.0, 0.30), (12, 30))
            pos = _lum_color(rng, (0.06, 0.14), (0.0, 0.16),
                             (222, 248))
            neg = _lum_color(rng, (0.58, 0.70), (0.25, 0.70),
                             (18, 40))
        themes.append(_finish(rng, field, pa, pb, pos, neg))
    return themes


def make_hue_close_lum_themes(n, seed):
    """Close-luminance hue-separated dark pairs (Cyprus-like).

    Both sets are dark and separated mainly by hue, luminance gap
    2 to 16, on a charcoal field with red and cream points. The
    majority orientation is neutral positive versus maroon
    negative; reversed and other-hue subvariants keep hue from
    becoming a pure sign shortcut in training.
    """
    rng = np.random.default_rng(seed)
    themes = []
    for _ in range(n):
        r = rng.random()
        field = _lum_color(rng, (0.0, 0.70), (0.02, 0.20), (18, 38))
        pa = _lum_color(rng, (-0.02, 0.03), (0.50, 0.88), (52, 88))
        pb = _lum_color(rng, (0.08, 0.14), (0.05, 0.28), (202, 240))
        gap = float(rng.uniform(2, 15))
        if r < 0.40:
            pos_lum = float(rng.uniform(38, 64))
            pos = _color_lum(rng, float(rng.uniform(0.0, 0.65)),
                             float(rng.uniform(0.0, 0.18)), pos_lum)
            neg = _color_lum(rng, float(rng.uniform(-0.02, 0.04)),
                             float(rng.uniform(0.45, 0.88)),
                             max(16.0, pos_lum - gap))
        elif r < 0.55:
            pos_lum = float(rng.uniform(40, 66))
            pos = _color_lum(rng, float(rng.uniform(-0.02, 0.04)),
                             float(rng.uniform(0.45, 0.88)), pos_lum)
            neg = _color_lum(rng, float(rng.uniform(0.0, 0.65)),
                             float(rng.uniform(0.0, 0.18)),
                             max(16.0, pos_lum - gap))
        elif r < 0.75:
            hues = [0.62, 0.38, 0.78, 0.50, 0.0, 0.08]
            h1, h2 = rng.choice(hues, size=2, replace=False)
            pos_lum = float(rng.uniform(45, 82))
            pos = _color_lum(rng, float(h1) + float(rng.uniform(-0.03, 0.03)),
                             float(rng.uniform(0.40, 0.85)), pos_lum)
            neg = _color_lum(rng, float(h2) + float(rng.uniform(-0.03, 0.03)),
                             float(rng.uniform(0.40, 0.85)),
                             max(20.0, pos_lum - float(rng.uniform(2, 17))))
            pa = _lum_color(rng, (0.0, 0.14), (0.0, 0.25), (70, 115))
        else:
            # Mid-luminance hue pair near the canonical sign
            # threshold: pale teal or tan positive, rust negative.
            field = _lum_color(rng, (0.0, 0.70), (0.02, 0.22),
                               (28, 52))
            pa = _lum_color(rng, (-0.02, 0.03), (0.40, 0.80),
                            (62, 98))
            pb = _lum_color(rng, (0.08, 0.14), (0.05, 0.28),
                            (188, 228))
            pos_lum = float(rng.uniform(102, 132))
            pos = _color_lum(
                rng, float(rng.choice([0.48, 0.38, 0.10, 0.62])),
                float(rng.uniform(0.15, 0.55)), pos_lum)
            neg = _color_lum(rng, float(rng.uniform(-0.01, 0.05)),
                             float(rng.uniform(0.45, 0.85)),
                             pos_lum - float(rng.uniform(4, 20)))
        themes.append(_finish(rng, field, pa, pb, pos, neg))
    return themes


def make_cream_on_cream_themes(n, seed):
    """Cream positive checkers on a cream field and cream points.

    Majority subvariant has both sets light (ivory versus pale
    tan or grey-cream), so both can vanish and the negative set
    is not rescued by darkness. A minority puts a muted red-brown
    negative against the cream positive.
    """
    rng = np.random.default_rng(seed)
    themes = []
    for _ in range(n):
        r = rng.random()
        field = _lum_color(rng, (0.08, 0.13), (0.12, 0.32),
                           (210, 236))
        if r < 0.55:
            pa = _lum_color(rng, (0.08, 0.13), (0.14, 0.36),
                            (200, 232))
            pb = _lum_color(rng, (0.06, 0.12), (0.10, 0.34),
                            (186, 220))
            pos_lum = float(rng.uniform(228, 246))
            pos = _color_lum(rng, float(rng.uniform(0.08, 0.13)),
                             float(rng.uniform(0.04, 0.20)), pos_lum)
            neg = _color_lum(rng, float(rng.uniform(0.05, 0.12)),
                             float(rng.uniform(0.10, 0.38)),
                             pos_lum - float(rng.uniform(32, 62)))
        elif r < 0.85:
            pa = _lum_color(rng, (0.08, 0.13), (0.14, 0.36),
                            (196, 230))
            pb = _lum_color(rng, (0.0, 0.06), (0.30, 0.65),
                            (92, 148))
            pos = _lum_color(rng, (0.08, 0.13), (0.04, 0.20),
                             (230, 248))
            neg = _lum_color(rng, (-0.01, 0.05), (0.35, 0.75),
                             (84, 132))
        else:
            field = _lum_color(rng, (0.07, 0.12), (0.08, 0.24),
                               (196, 224))
            pa = _lum_color(rng, (0.08, 0.13), (0.10, 0.30),
                            (198, 228))
            pb = _lum_color(rng, (0.05, 0.11), (0.08, 0.28),
                            (150, 190))
            pos = _lum_color(rng, (0.08, 0.13), (0.06, 0.24),
                             (214, 238))
            neg = _lum_color(rng, (0.04, 0.11), (0.06, 0.26),
                             (148, 182))
        themes.append(_finish(rng, field, pa, pb, pos, neg,
                              frame_lum=(70, 125),
                              table_lum=(105, 165)))
    return themes


def make_glossy_maroon_themes(n, seed):
    """Glossy maroon negative set; specular comes from the style.

    Majority orientation is matte black positive versus maroon
    negative at a small luminance gap, so a bright specular spot
    can raise the maroon read toward the positive set or wash the
    disc out. Minority is cream positive versus maroon on dark
    points. This is not the excluded sign-ambiguous tan family:
    the field is charcoal or navy and positive is lighter by
    construction in both subvariants.
    """
    rng = np.random.default_rng(seed)
    themes = []
    for _ in range(n):
        r = rng.random()
        if r < 0.35:
            field = _lum_color(rng, (0.0, 0.70), (0.02, 0.22),
                               (16, 36))
            pa = _lum_color(rng, (-0.02, 0.03), (0.50, 0.88),
                            (58, 96))
            pb = _lum_color(rng, (0.08, 0.14), (0.05, 0.28),
                            (200, 238))
            pos_lum = float(rng.uniform(40, 62))
            pos = _color_lum(rng, float(rng.uniform(0.0, 0.65)),
                             float(rng.uniform(0.0, 0.20)), pos_lum)
            neg = _color_lum(rng, float(rng.uniform(-0.02, 0.04)),
                             float(rng.uniform(0.50, 0.90)),
                             max(18.0, pos_lum
                                 - float(rng.uniform(5, 23))))
        else:
            field = _lum_color(rng, (0.55, 0.68), (0.10, 0.45),
                               (16, 38))
            pa = _lum_color(rng, (-0.02, 0.03), (0.45, 0.85),
                            (28, 52))
            pb = _lum_color(rng, (0.0, 0.65), (0.0, 0.30), (12, 32))
            pos = _lum_color(rng, (0.08, 0.14), (0.08, 0.32),
                             (208, 242))
            neg = _lum_color(rng, (-0.02, 0.04), (0.50, 0.90),
                             (32, 60))
        themes.append(_finish(rng, field, pa, pb, pos, neg))
    return themes


def make_low_contrast_themes(n, seed):
    """Muted mid-luminance palettes for low-contrast low stacks.

    Both checker sets sit close to the field and point colors with
    a 22 to 50 luminance gap. The low-stack position sampler and
    small diameter come from the hard18_lowstack style mode.
    """
    rng = np.random.default_rng(seed)
    themes = []
    for _ in range(n):
        r = rng.random()
        if r < 0.50:
            field = _lum_color(rng, (0.04, 0.12), (0.08, 0.35),
                               (76, 114))
            pa = _lum_color(rng, (0.04, 0.11), (0.10, 0.40),
                            (60, 102))
            pb = _lum_color(rng, (0.05, 0.12), (0.08, 0.32),
                            (66, 102))
            pos = _lum_color(rng, (0.06, 0.13), (0.08, 0.34),
                             (126, 156))
            neg = _lum_color(rng, (0.03, 0.11), (0.10, 0.42),
                             (68, 104))
        elif r < 0.80:
            field = _lum_color(rng, (0.48, 0.62), (0.12, 0.42),
                               (52, 88))
            pa = _lum_color(rng, (0.48, 0.62), (0.15, 0.48),
                            (42, 82))
            pb = _lum_color(rng, (0.0, 0.65), (0.0, 0.20),
                            (84, 118))
            pos = _lum_color(rng, (0.32, 0.50), (0.06, 0.30),
                             (128, 160))
            neg = _lum_color(rng, (0.45, 0.62), (0.12, 0.45),
                             (94, 132))
        else:
            field = _lum_color(rng, (0.06, 0.12), (0.06, 0.26),
                               (94, 128))
            pa = _lum_color(rng, (0.06, 0.12), (0.12, 0.38),
                            (108, 146))
            pb = _lum_color(rng, (0.04, 0.11), (0.08, 0.32),
                            (76, 114))
            pos = _lum_color(rng, (0.08, 0.13), (0.10, 0.34),
                             (142, 178))
            neg = _lum_color(rng, (0.05, 0.11), (0.08, 0.32),
                             (86, 122))
        themes.append(_finish(rng, field, pa, pb, pos, neg,
                              frame_lum=(35, 80),
                              table_lum=(55, 110)))
    return themes


def make_cast_shadow_themes(n, seed):
    """Palettes for a cast shadow band over the negative set.

    The band placement and strength come from the hard18_castneg
    style mode. Red negative checkers under the band darken toward
    maroon or black; cream positive checkers under the same band
    stay comparatively visible.
    """
    rng = np.random.default_rng(seed)
    themes = []
    for _ in range(n):
        r = rng.random()
        if r < 0.50:
            field = _lum_color(rng, (0.45, 0.68), (0.15, 0.55),
                               (20, 46))
            pa = _lum_color(rng, (-0.02, 0.03), (0.50, 0.88),
                            (46, 82))
            pb = _lum_color(rng, (0.45, 0.58), (0.35, 0.80),
                            (30, 62))
            pos = _lum_color(rng, (0.08, 0.14), (0.08, 0.32),
                             (206, 242))
            neg = _lum_color(rng, (-0.02, 0.03), (0.55, 0.92),
                             (52, 90))
        elif r < 0.80:
            field = _lum_color(rng, (0.55, 0.68), (0.15, 0.55),
                               (34, 66))
            pa = _lum_color(rng, (0.08, 0.14), (0.05, 0.28),
                            (198, 236))
            pb = _lum_color(rng, (-0.02, 0.03), (0.45, 0.85),
                            (42, 80))
            pos = _lum_color(rng, (0.06, 0.14), (0.0, 0.18),
                             (222, 248))
            neg = _lum_color(rng, (0.58, 0.70), (0.20, 0.65),
                             (14, 38))
        else:
            field = _lum_color(rng, (0.0, 0.70), (0.05, 0.35),
                               (16, 38))
            pa = _lum_color(rng, (-0.02, 0.03), (0.45, 0.85),
                            (30, 56))
            pb = _lum_color(rng, (0.0, 0.65), (0.0, 0.30), (12, 32))
            pos = _lum_color(rng, (-0.02, 0.03), (0.55, 0.92),
                             (78, 112))
            neg = _lum_color(rng, (0.0, 0.12), (0.0, 0.35), (12, 32))
        themes.append(_finish(rng, field, pa, pb, pos, neg))
    return themes


def make_dim_lowres_themes(n, seed):
    """Saturated broadcast palettes for dim low-resolution sources.

    Dimming, downscale, blur, and JPEG come from the
    hard18_dimlowres style mode plus the dim slice. Global dimming
    alone is mostly undone by per-board feature standardization;
    the resolution and quantization loss is the modeled effect.
    """
    rng = np.random.default_rng(seed)
    themes = []
    for _ in range(n):
        r = rng.random()
        if r < 0.45:
            field = _lum_color(rng, (0.42, 0.68), (0.25, 0.65),
                               (22, 52))
            pa = _lum_color(rng, (-0.02, 0.03), (0.50, 0.88),
                            (46, 84))
            pb = _lum_color(rng, (0.08, 0.14), (0.05, 0.28),
                            (196, 234))
            pos = _lum_color(rng, (0.08, 0.14), (0.06, 0.28),
                             (212, 244))
            neg = _lum_color(rng, (-0.02, 0.03), (0.55, 0.92),
                             (50, 90))
        elif r < 0.75:
            field = _lum_color(rng, (0.30, 0.68), (0.25, 0.65),
                               (24, 56))
            pa = _lum_color(rng, (0.58, 0.68), (0.45, 0.85),
                            (42, 84))
            pb = _lum_color(rng, (0.06, 0.14), (0.0, 0.18),
                            (204, 240))
            pos = _lum_color(rng, (0.06, 0.14), (0.0, 0.16),
                             (226, 250))
            neg = _lum_color(rng, (0.58, 0.70), (0.30, 0.75),
                             (20, 48))
        else:
            field = _lum_color(rng, (0.0, 0.65), (0.02, 0.25),
                               (52, 88))
            pa = _lum_color(rng, (-0.02, 0.03), (0.50, 0.88),
                            (54, 92))
            pb = _lum_color(rng, (0.0, 0.65), (0.0, 0.28), (16, 40))
            pos = _lum_color(rng, (-0.02, 0.03), (0.55, 0.92),
                             (80, 118))
            neg = _lum_color(rng, (0.0, 0.12), (0.0, 0.35), (14, 38))
        themes.append(_finish(rng, field, pa, pb, pos, neg))
    return themes


def make_combined_themes(n, seed):
    """Equal pool of the seven hard palettes (style adds pairing)."""
    makers = [make_dark_red_on_dark_themes, make_hue_close_lum_themes,
              make_cream_on_cream_themes, make_glossy_maroon_themes,
              make_low_contrast_themes, make_cast_shadow_themes,
              make_dim_lowres_themes]
    per = int(math.ceil(n / len(makers)))
    themes = []
    for i, maker in enumerate(makers):
        themes.extend(maker(per, seed + 7919 * i))
    rng = np.random.default_rng(seed + 104729)
    order = rng.permutation(len(themes))
    return [themes[int(i)] for i in order[:n]]


def make_control_themes(n, seed):
    """Classic plus real-board control palettes, cycled."""
    base = list(P.TRAIN_THEMES) + list(P.REAL_BOARD_THEMES)
    rng = np.random.default_rng(seed)
    return [base[int(i)] for i in rng.integers(0, len(base), size=n)]


FAMILY_MAKERS = {
    "control": make_control_themes,
    "dark_red_on_dark": make_dark_red_on_dark_themes,
    "hue_close_lum": make_hue_close_lum_themes,
    "cream_on_cream": make_cream_on_cream_themes,
    "glossy_maroon": make_glossy_maroon_themes,
    "low_contrast_low_stacks": make_low_contrast_themes,
    "cast_shadow_neg": make_cast_shadow_themes,
    "dim_lowres_jpeg": make_dim_lowres_themes,
    "combined_hard": make_combined_themes,
}

# validation_mix is the single-slice profile used for the v14
# synthetic error table. train_mix is the recommended chunk mix.
# style_mode_train mirrors cast and gloss targets on a minority of
# boards so the hardener alone is not a sign shortcut.
FAMILY_SPECS = {
    "control": {
        "description": "Classic and real-board palettes, mild style.",
        "style_mode": "mild",
        "style_mode_train": "mild",
        "validation_mix": (("clean", "mild", 1.0),),
        "train_mix": (("clean", "mild", 0.6), ("train", "mild", 0.4)),
        "share_of_hard18": 0.0,
    },
    "dark_red_on_dark": {
        "description": "Dark or red negative checkers close to both "
                       "dark point colors on a dark field.",
        "style_mode": "hard18_dark",
        "style_mode_train": "hard18_dark",
        "validation_mix": (("clean", "hard18_dark", 1.0),),
        "train_mix": (("clean", "hard18_dark", 0.55),
                      ("train", "hard18_dark", 0.30),
                      ("dim", "hard18_dark", 0.15)),
        "share_of_hard18": 0.20,
    },
    "hue_close_lum": {
        "description": "Dark pair separated mainly by hue, "
                       "luminance gap 2 to 16, charcoal field.",
        "style_mode": "hard18_hue",
        "style_mode_train": "hard18_hue",
        "validation_mix": (("clean", "hard18_hue", 1.0),),
        "train_mix": (("clean", "hard18_hue", 0.65),
                      ("train", "hard18_hue", 0.35)),
        "share_of_hard18": 0.12,
    },
    "cream_on_cream": {
        "description": "Cream positive on cream field and points, "
                       "majority both sets light.",
        "style_mode": "hard18_cream",
        "style_mode_train": "hard18_cream",
        "validation_mix": (("clean", "hard18_cream", 1.0),),
        "train_mix": (("clean", "hard18_cream", 0.65),
                      ("train", "hard18_cream", 0.35)),
        "share_of_hard18": 0.12,
    },
    "glossy_maroon": {
        "description": "Maroon negative with strong specular spot "
                       "and bevel, small gap to matte black or "
                       "cream on dark points.",
        "style_mode": "hard18_gloss",
        "style_mode_train": "hard18_gloss_either",
        "validation_mix": (("clean", "hard18_gloss", 1.0),),
        "train_mix": (("clean", "hard18_gloss_either", 0.65),
                      ("train", "hard18_gloss_either", 0.35)),
        "share_of_hard18": 0.08,
    },
    "low_contrast_low_stacks": {
        "description": "Muted mid-luminance palette, small "
                       "diameter, heights mostly 1 and 2.",
        "style_mode": "hard18_lowstack",
        "style_mode_train": "hard18_lowstack",
        "validation_mix": (("clean", "hard18_lowstack", 1.0),),
        "train_mix": (("clean", "hard18_lowstack", 0.55),
                      ("train", "hard18_lowstack", 0.30),
                      ("dim", "hard18_lowstack", 0.15)),
        "share_of_hard18": 0.18,
    },
    "cast_shadow_neg": {
        "description": "Diagonal cast shadow band placed to cover "
                       "most negative checker centers.",
        "style_mode": "hard18_castneg",
        "style_mode_train": "hard18_cast_either",
        "validation_mix": (("clean", "hard18_castneg", 1.0),),
        "train_mix": (("clean", "hard18_cast_either", 0.65),
                      ("train", "hard18_cast_either", 0.35)),
        "share_of_hard18": 0.14,
    },
    "dim_lowres_jpeg": {
        "description": "Dim saturated palette with downscale to "
                       "30 to 68 percent, blur, and JPEG 24 to 66.",
        "style_mode": "hard18_dimlowres",
        "style_mode_train": "hard18_dimlowres",
        "validation_mix": (("dim", "hard18_dimlowres", 1.0),),
        "train_mix": (("dim", "hard18_dimlowres", 0.60),
                      ("clean", "hard18_dimlowres", 0.25),
                      ("train", "hard18_dimlowres", 0.15)),
        "share_of_hard18": 0.16,
    },
    "combined_hard": {
        "description": "Hard palettes pooled, style randomly pairs "
                       "low stacks, cast band, downscale, gloss.",
        "style_mode": "hard18_combined",
        "style_mode_train": "hard18_combined",
        "validation_mix": (("train", "hard18_combined", 1.0),),
        "train_mix": (("train", "hard18_combined", 0.5),
                      ("clean", "hard18_combined", 0.3),
                      ("dim", "hard18_combined", 0.2)),
        "share_of_hard18": 0.0,
    },
}

HARD_FAMILIES = [name for name, spec in FAMILY_SPECS.items()
                 if spec["share_of_hard18"] > 0]

RECOMMENDED_CONFIG = {
    "hard18_share_of_total_rows": "0.15 to 0.18, as one auto_jitter "
                                  "hard chunk replacing the v17 "
                                  "hard17 chunk, not added on top "
                                  "of every v17 chunk",
    "example_2000_row_plan": {
        "main_id_plus_auto_jitter_rows": 1500,
        "hard18_auto_jitter_rows": 340,
        "shadow_mild_auto_jitter_rows": 80,
        "tall_auto_jitter_rows": 80,
    },
    "family_shares_of_hard18": {
        name: FAMILY_SPECS[name]["share_of_hard18"]
        for name in HARD_FAMILIES},
    "themes_per_family_train": 48,
    "themes_per_family_heldout_synthetic": 48,
    "theme_seed_rule": "train and held-out synthetic theme seeds "
                       "disjoint; board seeds disjoint from both",
    "variants": "auto_jitter for the hard chunk, matching the "
                "control strip mix; keep id rows in the main chunk "
                "for exact protection",
    "guardrails": "keep v17 exact-protection guardrails and "
                  "teacher replay; reject on exact loss even if "
                  "hard18 synthetic occupied rises; combined_hard "
                  "is a held-out synthetic stress set first, add "
                  "to training only in a later arm at most 5 "
                  "percent of hard18",
    "shortcut_mirrors": "cast target positive on 25 percent and "
                        "gloss on positive on 25 percent of those "
                        "family boards in training style modes; "
                        "hue family includes reversed orientation",
    "mandatory_review": True,
    "synthetic_is_not_real_accuracy": True,
}


def make_family_themes(family, n, seed):
    return FAMILY_MAKERS[family](int(n), int(seed))


def make_hard18_themes(n_per_family, seed, families=None):
    """Return {family: [themes]} with disjoint per-family seeds."""
    families = families or list(FAMILY_SPECS)
    return {family: make_family_themes(family, n_per_family,
                                       seed + 100003 * i)
            for i, family in enumerate(families)}


def hard18_chunk_plan(total_boards, seed0, themes_per_family=48,
                      variants=("auto_jitter",)):
    """Chunk list a track 1 style training loop can iterate.

    Each chunk: family, boards, themes, mix (slice, style, frac)
    tuples for prototype_v18.gen_mix, seed0, variants. Board
    counts follow RECOMMENDED_CONFIG family shares and sum to
    total_boards (rounding adjusted on the largest family).
    """
    counts = {}
    for family in HARD_FAMILIES:
        counts[family] = int(round(
            total_boards * FAMILY_SPECS[family]["share_of_hard18"]))
    diff = int(total_boards) - sum(counts.values())
    largest = max(counts, key=lambda f: counts[f])
    counts[largest] += diff
    plan = []
    for i, family in enumerate(HARD_FAMILIES):
        if counts[family] <= 0:
            continue
        plan.append({
            "family": family,
            "boards": counts[family],
            "themes": make_family_themes(
                family, themes_per_family, seed0 + 100003 * i),
            "mix": FAMILY_SPECS[family]["train_mix"],
            "seed0": int(seed0 + 100000 * (i + 1)),
            "variants": tuple(variants),
        })
    return plan


def generate_hard18_dataset(total_boards, seed0, workers=2,
                            themes_per_family=48,
                            variants=("auto_jitter",)):
    """Render the recommended hard chunk.

    Returns feats, labels, family_tags (one tag per row), counts.
    Rows follow chunk order; variants repeat per board as in
    prototype_v18.make_dataset.
    """
    plan = hard18_chunk_plan(total_boards, seed0,
                             themes_per_family=themes_per_family,
                             variants=variants)
    feats_parts, labels_parts, tags = [], [], []
    counts = {}
    for chunk in plan:
        feats, labels, chunk_counts = P.gen_mix(
            chunk["boards"], chunk["mix"], seed0=chunk["seed0"],
            themes=chunk["themes"], variants=chunk["variants"],
            workers=workers, label=f"hard18 {chunk['family']}")
        # gen_mix rounds each mix part, so trim to the planned
        # board count for exact chunk sizes.
        keep = chunk["boards"] * len(chunk["variants"])
        feats, labels = feats[:keep], labels[:keep]
        feats_parts.append(feats)
        labels_parts.append(labels)
        tags.extend([chunk["family"]] * len(labels))
        counts[chunk["family"]] = chunk_counts
    return (np.concatenate(feats_parts), np.concatenate(labels_parts),
            np.array(tags), counts)
