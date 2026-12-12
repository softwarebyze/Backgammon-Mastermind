"""Train on randomized point strips, never on evaluation photos. CPU PyTorch."""
import json
import sys
from pathlib import Path

import torch
from torch import nn

torch.manual_seed(408)
torch.set_num_threads(3)


def strips(n):
    def uniform(a, b):
        return torch.rand(n, 1, 1) * (b - a) + a

    # Units are point widths; a full half-board spans roughly six widths.
    x = (torch.arange(12)[None, None, :] + .5) / 12 - .5 + uniform(-.14, .14)
    y = (torch.arange(72)[None, :, None] + .5) / 72 * uniform(4.1, 6.8) + uniform(-.24, .14)
    field = uniform(.06, .85)
    image = torch.where(x.abs() * 2 < 1 - y / uniform(3.8, 5.6), uniform(.05, 1), field)
    # Broadcasts: rail intrusions, small dice on the points and neighboring stacks.
    image = torch.where(x.abs() > .5, uniform(.05, 1), image)
    die = ((x - uniform(-.5, .5)).abs() < uniform(.13, .3)) & ((y - uniform(0, 7)).abs() < .22)
    image = torch.where(die & (uniform(0, 1) < .28), uniform(0, 1), image)
    image = torch.where(y < 0, uniform(.1, .8), image)
    count = torch.randint(-5, 10, (n, 1, 1)).clamp(min=0)
    radius = uniform(.405, .502)
    start = radius + uniform(0, .105)
    step = torch.minimum(radius * uniform(2, 2.13),
                         (y[:, -1:] * uniform(.865, .94) - start - radius) /
                         (count - 1).clamp(min=1))
    color = uniform(.04, 1)
    ring = uniform(.58, .8)
    strength = uniform(-.22, .22)
    for i in range(9):
        dy = y - start - i * step
        distance = ((x + uniform(-.02, .02)).square() + dy.square()).sqrt() / radius
        face = color * (1 - .27 * distance.pow(6)) - .07 * (x + dy)
        face += strength * ((distance - ring).abs() < .06)
        face = torch.where(distance > .94, uniform(.03, .9), face)
        image = torch.where((count > i) & (distance < 1), face, image)
    image = image * uniform(.55, 1.15) + uniform(-.02, .04) * y
    image = image.clamp(0, 1) + torch.randn_like(image) * uniform(.002, .03)
    blur = nn.functional.avg_pool2d(image[:, None], 3, 1, 1, count_include_pad=False)[:, 0]
    image = torch.lerp(image, blur, uniform(0, 1))
    return ((image - image.mean((1, 2), keepdim=True)) /
            image.std((1, 2), keepdim=True).clamp(min=.07))[:, None], count.flatten()


model = nn.Sequential(
    nn.Conv2d(1, 8, 3, 2, 1), nn.ReLU(),
    nn.Conv2d(8, 12, 3, 2, 1), nn.ReLU(),
    nn.Conv2d(12, 16, 3, 2, 1), nn.ReLU(),
    nn.Flatten(), nn.Linear(288, 32), nn.ReLU(), nn.Linear(32, 10))
optimizer = torch.optim.AdamW(model.parameters(), lr=.003)
schedule = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, 5000, .0002)
for iteration in range(5000):
    inputs, targets = strips(128)
    scores = model(inputs)
    loss = nn.functional.cross_entropy(scores, targets)
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()
    schedule.step()
    if iteration % 250 == 249:
        print(iteration + 1, loss.item(), (scores.argmax(1) == targets).sum().item(), flush=True)
        weights = [[round(v, 6) for v in p.detach().flatten().tolist()] for p in model.parameters()]
        Path(sys.argv[1]).write_text(json.dumps(weights, separators=(',', ':')) + '\n')
