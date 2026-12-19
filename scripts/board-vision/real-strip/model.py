import torch
from torch import nn


class StripCountNet(nn.Module):
    def __init__(self, classes=9, hidden=64, in_ch=1):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(in_ch, 12, 3, stride=2, padding=(1, 0)),
            nn.ReLU(inplace=True),
            nn.Conv2d(12, 20, 3, stride=2, padding=(1, 0)),
            nn.ReLU(inplace=True),
            nn.Conv2d(20, 24, 3, stride=(2, 2), padding=(1, 0)),
            nn.ReLU(inplace=True),
            nn.Conv2d(24, 16, (5, 1), padding=(2, 0)),
            nn.ReLU(inplace=True),
        )
        self.head = nn.Sequential(
            nn.Flatten(),
            nn.Linear(16 * 10, hidden),
            nn.ReLU(inplace=True),
            nn.Linear(hidden, classes),
        )

    def forward(self, x):
        x = self.features(x)
        x = nn.functional.adaptive_avg_pool2d(x, (10, 1))
        return self.head(x)


class StripCountWideNet(nn.Module):
    """Position-aware wide-strip counter (24 columns, coarse x preserved)."""

    def __init__(self, classes=9, hidden=64, in_ch=1):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(in_ch, 12, 3, stride=(2, 1), padding=(1, 1)),
            nn.ReLU(inplace=True),
            nn.Conv2d(12, 20, 3, stride=(2, 1), padding=(1, 1)),
            nn.ReLU(inplace=True),
            nn.Conv2d(20, 28, 3, stride=(2, 2), padding=(1, 1)),
            nn.ReLU(inplace=True),
            nn.Conv2d(28, 32, 3, stride=(2, 2), padding=(1, 1)),
            nn.ReLU(inplace=True),
            nn.Conv2d(32, 32, (5, 3), stride=(2, 1), padding=(2, 1)),
            nn.ReLU(inplace=True),
        )
        self.head = nn.Sequential(
            nn.Flatten(),
            nn.Linear(32 * 3 * 6, hidden),
            nn.ReLU(inplace=True),
            nn.Linear(hidden, classes),
        )

    def forward(self, x):
        return self.head(self.features(x))


class StripOffsetNet(nn.Module):
    """Predict the checker-stack center column in a wide strip."""

    def __init__(self, in_ch=4, hidden=64):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(in_ch, 12, 3, stride=(2, 1), padding=(1, 1)),
            nn.ReLU(inplace=True),
            nn.Conv2d(12, 20, 3, stride=(2, 1), padding=(1, 1)),
            nn.ReLU(inplace=True),
            nn.Conv2d(20, 28, 3, stride=(2, 2), padding=(1, 1)),
            nn.ReLU(inplace=True),
            nn.Conv2d(28, 32, 3, stride=(2, 2), padding=(1, 1)),
            nn.ReLU(inplace=True),
            nn.Conv2d(32, 32, (5, 3), stride=(2, 1), padding=(2, 1)),
            nn.ReLU(inplace=True),
        )
        self.head = nn.Sequential(
            nn.Flatten(),
            nn.Linear(32 * 3 * 6, hidden),
            nn.ReLU(inplace=True),
            nn.Linear(hidden, 24),
        )

    def forward(self, x):
        f = self.head(self.features(x))
        p = torch.softmax(f, dim=-1)
        xs = torch.arange(24, device=x.device, dtype=x.dtype)
        return (p * xs).sum(dim=-1)
