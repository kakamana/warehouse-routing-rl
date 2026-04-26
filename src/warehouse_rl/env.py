"""Custom Gymnasium env for warehouse picker routing.

Discrete action = next item index to visit. Used by `models.train_dqn`.
"""
from __future__ import annotations

import numpy as np

try:
    import gymnasium as gym
    from gymnasium import spaces
    _HAS_GYM = True
except ImportError:
    _HAS_GYM = False


if _HAS_GYM:

    class PickerEnv(gym.Env):
        """Pick-list routing as an MDP.

        Observation: [picker_xy, depot_xy, item_mask, item_xy_pad].
        Action: discrete in [0, n_items] -- index n_items means "return to depot".
        Reward: -step_distance per move + completion bonus.
        """

        metadata = {"render_modes": []}

        def __init__(self, D: np.ndarray, items_xy: list[tuple[int, int]],
                     depot_xy: tuple[int, int], max_items: int = 12,
                     completion_bonus: float = 5.0):
            super().__init__()
            self.D = np.asarray(D)  # pairwise distance: index 0 = depot
            self.items_xy = items_xy
            self.depot_xy = depot_xy
            self.n = len(items_xy)
            self.max_items = max_items
            self.completion_bonus = completion_bonus

            self.action_space = spaces.Discrete(max_items + 1)  # 0..n-1 = items, last = depot
            obs_dim = 4 + max_items + 2 * max_items  # picker(2) + depot(2) + mask(max) + xy(2*max)
            self.observation_space = spaces.Box(low=-1.0, high=20.0, shape=(obs_dim,),
                                                dtype=np.float32)
            self.reset()

        def _obs(self) -> np.ndarray:
            mask = np.zeros(self.max_items, dtype=np.float32)
            xy = np.zeros(2 * self.max_items, dtype=np.float32)
            for i, item in enumerate(self.items_xy):
                if i >= self.max_items:
                    break
                mask[i] = 0.0 if i in self.visited else 1.0
                xy[2 * i] = item[0]; xy[2 * i + 1] = item[1]
            picker = np.array(self.picker_xy, dtype=np.float32)
            depot = np.array(self.depot_xy, dtype=np.float32)
            return np.concatenate([picker, depot, mask, xy])

        def reset(self, seed: int | None = None, options=None):
            super().reset(seed=seed)
            self.picker_xy = self.depot_xy
            self.last_idx = 0  # depot is index 0 in self.D
            self.visited: set[int] = set()
            self.steps = 0
            return self._obs(), {}

        def step(self, action: int):
            self.steps += 1
            # action == max_items -> return to depot
            if action == self.max_items or action >= self.n:
                cost = float(self.D[self.last_idx, 0])
                self.picker_xy = self.depot_xy
                done = len(self.visited) == self.n
                reward = -cost + (self.completion_bonus if done else -2.0)
                return self._obs(), float(reward), bool(done), False, {}
            if action in self.visited:
                # invalid pick: small penalty + no movement
                return self._obs(), -1.0, False, False, {}
            target_idx = action + 1  # +1 because depot is index 0 in D
            cost = float(self.D[self.last_idx, target_idx])
            self.last_idx = target_idx
            self.picker_xy = self.items_xy[action]
            self.visited.add(action)
            reward = -cost
            done = False
            if len(self.visited) == self.n:
                # auto-return to depot on completion
                reward -= float(self.D[self.last_idx, 0])
                reward += self.completion_bonus
                done = True
            return self._obs(), float(reward), bool(done), False, {}
