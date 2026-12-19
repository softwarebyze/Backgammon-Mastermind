"""Find checkers on the center bar and classify their player side."""
import numpy as np

SCORE_MIN = 20.0
INNER_GRAD_MAX = 10.0
SEARCH_X = np.arange(288, 313, 2)
SEARCH_Y = np.arange(130, 371, 2)
SEARCH_R = np.arange(17, 27)
ANGLES = np.linspace(0, 2 * np.pi, 48, endpoint=False)
COS = np.cos(ANGLES)
SIN = np.sin(ANGLES)


def luma(rgb):
    return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]


def _gradients(rect):
    gray = rect.mean(axis=2)
    gx = np.zeros_like(gray)
    gy = np.zeros_like(gray)
    gx[:, 1:-1] = (gray[:, 2:] - gray[:, :-2]) / 2.0
    gy[1:-1, :] = (gray[2:, :] - gray[:-2, :]) / 2.0
    return gx, gy


def detect_bar(rect):
    """Return the best circular checker candidate on the bar, or None."""
    gx, gy = _gradients(rect)
    best_score, best = -1.0, None
    for radius in SEARCH_R:
        for cy in SEARCH_Y:
            ys = np.clip(np.round(cy + radius * SIN).astype(int), 1, 498)
            for cx in SEARCH_X:
                xs = np.clip(np.round(cx + radius * COS).astype(int), 1, 598)
                radial = np.abs(gx[ys, xs] * COS + gy[ys, xs] * SIN)
                score = float(np.mean(np.minimum(radial, 40.0)) + 0.25 * np.mean(radial))
                if score > best_score:
                    best_score, best = score, (int(cx), int(cy), int(radius))
    if best is None or best_score < SCORE_MIN:
        return None
    cx, cy, radius = best
    yy, xx = np.ogrid[: rect.shape[0], : rect.shape[1]]
    inner = (xx - cx) ** 2 + (yy - cy) ** 2 <= (0.55 * radius) ** 2
    inner_grad = float(np.hypot(gx, gy)[inner].mean())
    if inner_grad > INNER_GRAD_MAX:
        return None
    rgb = rect[inner].mean(axis=0)
    return {
        "cx": cx,
        "cy": cy,
        "r": radius,
        "score": best_score,
        "inner_grad": inner_grad,
        "rgb": [float(v) for v in rgb],
        "luma": float(luma(rgb)),
    }


def read_bar(rect, threshold):
    """Return ((positive, negative), diagnostic detection)."""
    detection = detect_bar(rect)
    if detection is None or threshold is None:
        return (0, 0), detection
    if detection["luma"] >= threshold:
        return (1, 0), detection
    return (0, 1), detection
