"""Routing policies:

1. `solve_greedy_nn`     -- nearest-neighbor baseline.
2. `solve_two_opt`       -- 2-opt local search.
3. `solve_or_tools_like` -- pure-Python OR-Tools-style heuristic (NN + 2-opt + Or-opt).
4. `train_dqn`           -- DQN over the custom PickerEnv (production track).
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib
import numpy as np

MODEL_DIR = Path(__file__).resolve().parents[2] / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Heuristic solvers (re-export from data module so notebooks have one home)
# ---------------------------------------------------------------------------

def solve_greedy_nn(D: np.ndarray) -> tuple[list[int], int]:
    from .data import greedy_nn
    return greedy_nn(D)


def solve_two_opt(D: np.ndarray) -> tuple[list[int], int]:
    from .data import greedy_nn, two_opt
    seq, _ = greedy_nn(D)
    return two_opt(seq, D)


def solve_or_tools_like(D: np.ndarray) -> tuple[list[int], int]:
    from .data import greedy_nn, two_opt, or_opt
    seq, _ = greedy_nn(D)
    seq, _ = two_opt(seq, D)
    return or_opt(seq, D, segment=2)


# ---------------------------------------------------------------------------
# DQN production track
# ---------------------------------------------------------------------------

def train_dqn(env, total_timesteps: int = 30_000):
    """Stable-Baselines3 DQN. Pass the custom PickerEnv from `env.py`."""
    try:
        from stable_baselines3 import DQN
    except ImportError as e:
        raise RuntimeError("stable-baselines3 required for the production track.") from e
    model = DQN("MlpPolicy", env, verbose=0, learning_rate=5e-4,
                buffer_size=20_000, learning_starts=1_000, batch_size=64)
    model.learn(total_timesteps=total_timesteps)
    return model


# ---------------------------------------------------------------------------
# Persistence
# ---------------------------------------------------------------------------

def save_routing_summary(stats: dict[str, Any], name: str = "routing_summary.pkl") -> Path:
    path = MODEL_DIR / name
    joblib.dump(stats, path)
    return path
