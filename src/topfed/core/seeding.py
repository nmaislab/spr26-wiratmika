"""Deterministic seeding for reproducible runs.

The canonical seeding entry point for the project. The deterministic-cudnn
flag is intentionally left off: it is only required for strict bit-level
reproducibility, and the per-round seeds combined with torch.manual_seed are
sufficient for the experimental statistical tests.
"""

from __future__ import annotations

import os
import random

import numpy as np
import torch


def set_all_seeds(seed: int) -> None:
    os.environ["PYTHONHASHSEED"] = str(seed)
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def derive_round_seed(run_seed: int, round_num: int) -> int:
    return (run_seed * 1_000_003 + round_num) & 0x7FFFFFFF
