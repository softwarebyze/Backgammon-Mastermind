#!/usr/bin/env python3
"""Classical side-snapping refinement for CNN corner quads, iter9.

Pattern search over the four side lines (parallel offsets) and
corner moves, bounded near the CNN quad, maximizing side edge
support with the gradient component perpendicular to each side plus
inside-versus-outside color contrast along each side. Adopted only
if it improves held-out simulation scenes; see eval_refine.py.
No em dashes.
"""
import numpy as np
from PIL import Image


class _Img:
    def __init__(self, path_or_array, work_width=720):
        if isinstance(path_or_array, str):
            im = Image.open(path_or_array).convert("RGB")
        else:
            im = Image.fromarray(path_or_array)
        self.orig_w, self.orig_h = im.size
        self.scale = work_width / self.orig_w
        small = im.resize((work_width, max(1, int(round(self.orig_h * self.scale)))))
        self.rgb = np.asarray(small).astype(np.float32)
        self.h, self.w = self.rgb.shape[:2]
        gray = self.rgb.mean(axis=2)
        gx = np.zeros_like(gray)
        gy = np.zeros_like(gray)
        gx[:, 1:-1] = gray[:, 2:] - gray[:, :-2]
        gy[1:-1, :] = gray[2:, :] - gray[:-2, :]
        self.gx = np.minimum(np.abs(gx), 70.0)
        self.gy = np.minimum(np.abs(gy), 70.0)

    def sample(self, pts, arr):
        xi = np.clip(np.round(pts[:, 0]).astype(int), 0, self.w - 1)
        yi = np.clip(np.round(pts[:, 1]).astype(int), 0, self.h - 1)
        return arr[yi, xi]


def quad_score(img, quad):
    """quad (4,2) working px TL TR BR BL. Higher is better."""
    quad = np.asarray(quad, float)
    center = quad.mean(axis=0)
    total = 0.0
    t = np.linspace(0.04, 0.96, 44)
    for i in range(4):
        p0, p1 = quad[i], quad[(i + 1) % 4]
        edge = p1 - p0
        length = np.linalg.norm(edge)
        if length < 30:
            return -1e9
        normal = np.array([-edge[1], edge[0]]) / length
        mid = (p0 + p1) / 2
        if np.dot(normal, center - mid) < 0:
            normal = -normal  # normal points inward
        pts = p0 + np.outer(t, edge)
        # Perpendicular gradient: horizontal sides use gy, vertical gx,
        # weighted by normal components.
        g = (abs(normal[1]) * img.sample(pts, img.gy)
             + abs(normal[0]) * img.sample(pts, img.gx))
        # Dilate by sampling offset lines and taking max.
        for off in (-2.0, 2.0):
            g = np.maximum(g, abs(normal[1]) * img.sample(pts + off * normal, img.gy)
                           + abs(normal[0]) * img.sample(pts + off * normal, img.gx))
        edge_support = float(np.mean(np.minimum(g, 55.0)))
        inside = img.sample(pts + 6.0 * normal, img.rgb).mean(axis=0)
        outside = img.sample(pts - 6.0 * normal, img.rgb).mean(axis=0)
        contrast = min(float(np.linalg.norm(inside - outside)), 90.0)
        total += edge_support + 0.35 * contrast
    return total


def refine_quad(path_or_array, corners_px, max_move_frac=0.035):
    """Refine corners (original px) near the input quad.

    max_move_frac bounds each corner move as a fraction of image
    width, so refinement cannot jump to a tray or case outer edge
    far from the CNN estimate.
    """
    img = _Img(path_or_array)
    quad0 = np.array(corners_px, float) * img.scale
    quad = quad0.copy()
    best = quad_score(img, quad)
    max_move = max_move_frac * img.w
    for step in (10.0, 6.0, 3.0, 1.5):
        improved = True
        rounds = 0
        while improved and rounds < 3:
            improved = False
            rounds += 1
            moves = []
            # Side-parallel offsets: move both corners of a side along
            # the inward normal direction of that side.
            center = quad.mean(axis=0)
            for i in range(4):
                p0, p1 = quad[i], quad[(i + 1) % 4]
                edge = p1 - p0
                normal = np.array([-edge[1], edge[0]]) / np.linalg.norm(edge)
                if np.dot(normal, center - (p0 + p1) / 2) < 0:
                    normal = -normal
                for delta in (-step, step):
                    m = np.zeros((4, 2))
                    m[i] += delta * normal
                    m[(i + 1) % 4] += delta * normal
                    moves.append(m)
            for corner in range(4):
                for axis in range(2):
                    for delta in (-step, step):
                        m = np.zeros((4, 2))
                        m[corner, axis] = delta
                        moves.append(m)
            for m in moves:
                trial = quad + m
                if np.abs(trial - quad0).max() > max_move:
                    continue
                score = quad_score(img, trial)
                if score > best + 1e-6:
                    quad, best = trial, score
                    improved = True
    inv = 1.0 / img.scale
    return [(float(x * inv), float(y * inv)) for x, y in quad], best
