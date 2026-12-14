"""Train an offline checker-center heatmap on generated point strips only.

Run with Python 3.12, numpy, opencv-python-headless and torch.
No player photos or broadcast frames are used as training images.
"""

import json
import random
from pathlib import Path

import cv2
import numpy as np
import torch
from torch import nn

torch.manual_seed(979)
torch.set_num_threads(5)
np.random.seed(979)
random.seed(979)
cv2.setNumThreads(1)
u = random.uniform
H, W, S = 80, 16, 4


def shade(c, f):
    return tuple(int(min(255, max(0, v * f))) for v in c)


def color():
    base = u(20, 225)
    return tuple(int(min(255, max(0, base + u(-65, 65)))) for _ in range(3))


def sample():
    img = np.empty((S * H, S * W, 3), dtype=np.uint8)
    img[:] = color()
    rail = int(u(0, 8) * S)
    x = u(6.1, 9.9) * S
    pitch = 12 * S
    heights = u(45, 74) * S
    bars = random.random() < 0.08
    if not bars:
        tri = [color(), color()]
        for col in (-1, 0, 1):
            p = x + col * pitch
            cv2.fillConvexPoly(
                img,
                np.int32(
                    [
                        [p - pitch / 2, rail],
                        [p + pitch / 2, rail],
                        [p + u(-4, 4), heights],
                    ]
                ),
                tri[col % 2],
            )
    img[:rail] = color()
    if rail and u(0, 1) < 0.5:
        img[rail - 1 : rail + 1] = color()
    if u(0, 1) < 0.25:
        y = int(u(52, 80) * S)
        cv2.rectangle(img, (0, y), (S * W, y + int(u(2, 10))), color(), -1)
    target = np.zeros(H // 2, dtype=np.float32)
    rx = u(0.417, 0.505) * pitch
    ry = rx * u(0.84, 1.14)
    rim = u(0.04, 0.16)
    for col in (-1, 1, 0):
        c = color()
        count = random.choice([0, 0, 0, 1, 2, 3, 4, 5, 5, 6])
        if bars and col == 0:
            count = random.choice([0, 0, 0, 1, 2])
        y = rail + ry + u(-2, 4)
        if bars:
            y += u(0, 38) * S
        for j in range(count):
            if y > (H - 3) * S:
                break
            cx = round(x + pitch * col + u(-0.042, 0.042) * pitch)
            center = cx, round(y)
            axes = round(rx), round(ry)
            cv2.ellipse(
                img,
                (cx + random.randint(0, 5), center[1] + random.randint(1, 6)),
                axes,
                0,
                0,
                360,
                shade(c, u(0.08, 0.6)),
                -1,
            )
            cv2.ellipse(img, center, axes, 0, 0, 360, shade(c, u(0.82, 1.15)), -1)
            if random.random() < 0.72:
                cv2.ellipse(
                    img,
                    center,
                    axes,
                    0,
                    0,
                    360,
                    random.choice([shade(c, u(0.35, 0.8)), shade(c, 1.65), color()]),
                    max(1, int(rx * rim)),
                )
            if random.random() < 0.38:
                r = u(0.5, 0.84)
                cv2.ellipse(
                    img,
                    center,
                    (int(rx * r), int(ry * r)),
                    0,
                    0,
                    360,
                    shade(c, u(0.6, 1.45)),
                    2,
                )
            if col == 0:
                target = np.maximum(
                    target,
                    np.exp(-0.5 * ((np.arange(H // 2) * 2 + 1 - y / S) / 1.3) ** 2),
                )
            y += ry * u(1.89, 2.15)
    if random.random() < 0.25:
        y = int(u(0, H) * S)
        img[y : y + random.randint(2, 6)] = color()
    patch = cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA)
    if u(0, 1) < 0.68:
        patch = cv2.GaussianBlur(patch, (5, 5), u(0.3, 0.9))
    return patch, target


model = nn.Sequential(
    nn.Conv2d(3, 10, 3, stride=2, padding=(1, 0)),
    nn.ReLU(),
    nn.Conv2d(10, 16, 3, stride=(1, 2), padding=(1, 0)),
    nn.ReLU(),
    nn.Conv2d(16, 20, (5, 3), padding=(2, 0)),
    nn.ReLU(),
    nn.Conv2d(20, 12, (5, 1), padding=(2, 0)),
    nn.ReLU(),
    nn.Conv2d(12, 1, 1),
)
opt = torch.optim.AdamW(model.parameters(), lr=0.003)
inputs, labels = zip(*(sample() for _ in range(32000)))
images = torch.from_numpy(np.stack(inputs)).permute(0, 3, 1, 2).float()
truth = torch.from_numpy(np.stack(labels)).float()
out = Path(__file__).resolve().parents[2] / "assets/board-vision/stack-model.json"
for epoch in range(18):
    if epoch == 13:
        opt.param_groups[0]["lr"] = 0.001
    for ids in torch.randperm(len(images)).split(128):
        x = images[ids]
        x += torch.randn_like(x) * torch.rand(len(x), 1, 1, 1) * 7
        x = (x - x.mean((2, 3), keepdim=True)) / x.std(
            (2, 3), keepdim=True, correction=0
        ).clamp(min=18)
        pred = model(x)[:, 0, :, 0]
        loss = nn.functional.binary_cross_entropy_with_logits(pred, truth[ids])
        opt.zero_grad()
        loss.backward()
        opt.step()
    print(epoch, loss.item(), flush=True)
    layers = []
    for m in model:
        if isinstance(m, nn.Conv2d):
            layers.append(
                dict(
                    input=m.in_channels,
                    output=m.out_channels,
                    rows=m.kernel_size[0],
                    cols=m.kernel_size[1],
                    sy=m.stride[0],
                    sx=m.stride[1],
                    bias=m.bias.tolist(),
                    weight=[round(v, 6) for v in m.weight.flatten().tolist()],
                )
            )
    out.write_text(json.dumps(layers, separators=(",", ":")) + "\n")
