#!/usr/bin/env python3
"""Iter17 rectified-board verifier CNN plus geometry scalars.

Input 120x96 rectified board crop and 6 geometry features.
No presence or peak inputs. No em dashes.
"""
import torch
import torch.nn as nn


def conv(cin, cout, stride=1):
    return nn.Sequential(
        nn.Conv2d(cin, cout, 3, stride=stride, padding=1, bias=False),
        nn.BatchNorm2d(cout), nn.ReLU(inplace=True))


class Verifier(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(3, 16, 5, stride=2, padding=2, bias=False),
            nn.BatchNorm2d(16), nn.ReLU(inplace=True),
            conv(16, 16),
            conv(16, 32, 2), conv(32, 32),
            conv(32, 64, 2), conv(64, 64),
            conv(64, 64, 2), conv(64, 64),
        )
        self.pool = nn.AdaptiveAvgPool2d((3, 4))
        self.head = nn.Sequential(
            nn.Flatten(), nn.Linear(64 * 3 * 4 + 6, 64),
            nn.ReLU(inplace=True), nn.Dropout(0.15),
            nn.Linear(64, 1))

    def forward(self, x, feats):
        z = self.pool(self.net(x)).flatten(1)
        return self.head(torch.cat([z, feats], dim=1)).squeeze(1)
