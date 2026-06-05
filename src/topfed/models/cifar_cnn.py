"""CIFAR-10 CNN backbone.

Two 5x5 conv layers (32 then 64 filters) with ReLU and 2x2 max pooling, then
FC(512) -> FC(10). No padding, matching the FedAvg-style simple CNN commonly
used as a reference for FL poisoning studies.

Spatial reduction on a 32x32 input: 32 -> 28 -> 14 -> 10 -> 5, giving a
flatten dimension of 64 * 5 * 5 = 1600.
"""

from __future__ import annotations

import torch
from torch import nn

CIFAR10_NUM_CLASSES = 10


class CifarCNN(nn.Module):
    def __init__(self, num_classes: int = CIFAR10_NUM_CLASSES) -> None:
        super().__init__()
        self.conv1 = nn.Conv2d(3, 32, kernel_size=5)
        self.conv2 = nn.Conv2d(32, 64, kernel_size=5)
        self.pool = nn.MaxPool2d(2, 2)
        self.fc1 = nn.Linear(64 * 5 * 5, 512)
        self.fc2 = nn.Linear(512, num_classes)
        self.relu = nn.ReLU(inplace=True)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.pool(self.relu(self.conv1(x)))
        x = self.pool(self.relu(self.conv2(x)))
        x = torch.flatten(x, 1)
        x = self.relu(self.fc1(x))
        return self.fc2(x)
