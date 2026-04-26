"""Synthetic warehouse-layout + pick-list + optimal-route generator.

Run as:
    python -m warehouse_rl.data
"""
from __future__ import annotations

import json
from itertools import permutations
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
RAW = DATA_DIR / "raw"
PROCESSED = DATA_DIR / "processed"

N_WAREHOUSES = 1000
N_PICKLISTS_PER = 10
PICKLIST_SIZE_RANGE = (3, 12)


def _make_layout(rng: np.random.Generator) -> dict[str, Any]:
    """Build one rectangular layout with rack rows and a depot at the bottom."""
    w = int(rng.integers(8, 15))
    h = int(rng.integers(6, 11))
    racks: list[tuple[int, int]] = []
    # Place racks in alternating rows: rows 1, 3, 5, ... internal; aisles in even rows
    for y in range(1, h - 1, 2):
        for x in range(1, w - 1):
            racks.append((x, y))
    # Drop ~10% of racks at random to create gaps
    keep = rng.random(len(racks)) > 0.1
    racks = [r for r, k in zip(racks, keep) if k]
    depot = (int(w // 2), 0)
    return {"grid_w": w, "grid_h": h, "racks": racks, "depot": depot}


def _bfs_distance(start: tuple[int, int], target: tuple[int, int],
                  free: set[tuple[int, int]], w: int, h: int) -> int:
    """BFS shortest path on the free-cell grid (Manhattan moves)."""
    if start == target:
        return 0
    from collections import deque
    seen = {start}
    q = deque([(start, 0)])
    while q:
        (x, y), d = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) == target:
                return d + 1
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) in free and (nx, ny) not in seen:
                seen.add((nx, ny))
                q.append(((nx, ny), d + 1))
    return 10**6  # unreachable -> huge cost


def _pairwise(nodes: list[tuple[int, int]], free: set, w: int, h: int) -> np.ndarray:
    """Pairwise BFS distance matrix among `nodes`. Note: rack cells aren't
    walkable, so distance to a rack = distance to the nearest adjacent free
    cell + 1 (we approximate by treating the rack cell as free for the sole
    purpose of computing the picker-stop distance).
    """
    n = len(nodes)
    D = np.zeros((n, n), dtype=int)
    aug_free = set(free) | set(nodes)
    for i in range(n):
        for j in range(i + 1, n):
            d = _bfs_distance(nodes[i], nodes[j], aug_free, w, h)
            D[i, j] = D[j, i] = d
    return D


def tsp_brute(D: np.ndarray) -> tuple[list[int], int]:
    """Brute-force TSP with depot fixed at index 0. Returns (perm, cost)."""
    best_cost = 10**9
    best_perm: list[int] = []
    other = list(range(1, len(D)))
    for perm in permutations(other):
        seq = [0, *perm, 0]
        cost = sum(D[seq[k], seq[k + 1]] for k in range(len(seq) - 1))
        if cost < best_cost:
            best_cost, best_perm = cost, list(perm)
    return [0, *best_perm, 0], int(best_cost)


def two_opt(seq: list[int], D: np.ndarray) -> tuple[list[int], int]:
    """Standard 2-opt local search. Depot is fixed at index 0 (start = end)."""
    s = list(seq)
    improved = True
    while improved:
        improved = False
        for i in range(1, len(s) - 2):
            for j in range(i + 1, len(s) - 1):
                if j - i == 1:
                    continue
                a, b, c, d = s[i - 1], s[i], s[j], s[j + 1]
                if D[a, b] + D[c, d] > D[a, c] + D[b, d]:
                    s[i:j + 1] = s[i:j + 1][::-1]
                    improved = True
    cost = int(sum(D[s[k], s[k + 1]] for k in range(len(s) - 1)))
    return s, cost


def or_opt(seq: list[int], D: np.ndarray, segment: int = 2) -> tuple[list[int], int]:
    """Move a contiguous segment of size `segment` to a better position."""
    s = list(seq)
    improved = True
    while improved:
        improved = False
        for i in range(1, len(s) - segment):
            for j in range(1, len(s) - 1):
                if i <= j < i + segment:
                    continue
                seg = s[i:i + segment]
                rest = s[:i] + s[i + segment:]
                target = j if j < i else j - segment
                cand = rest[:target] + seg + rest[target:]
                old = sum(D[s[k], s[k + 1]] for k in range(len(s) - 1))
                new = sum(D[cand[k], cand[k + 1]] for k in range(len(cand) - 1))
                if new < old:
                    s = cand
                    improved = True
                    break
            if improved:
                break
    cost = int(sum(D[s[k], s[k + 1]] for k in range(len(s) - 1)))
    return s, cost


def greedy_nn(D: np.ndarray) -> tuple[list[int], int]:
    n = len(D)
    visited = {0}
    seq = [0]
    while len(visited) < n:
        last = seq[-1]
        cands = [(D[last, j], j) for j in range(n) if j not in visited]
        cands.sort()
        seq.append(cands[0][1])
        visited.add(cands[0][1])
    seq.append(0)
    cost = int(sum(D[seq[k], seq[k + 1]] for k in range(len(seq) - 1)))
    return seq, cost


def best_route(D: np.ndarray, n_items: int) -> tuple[list[int], int]:
    """Brute-force when small, NN+2opt+Or-opt when large."""
    if n_items <= 8:
        return tsp_brute(D)
    seq, _ = greedy_nn(D)
    seq, _ = two_opt(seq, D)
    seq, c = or_opt(seq, D, segment=2)
    return seq, c


def make_processed(seed: int = 42) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    warehouses = []
    pick_lists = []
    opt_routes = []
    pick_id = 0
    for wh_id in range(N_WAREHOUSES):
        layout = _make_layout(rng)
        w, h = layout["grid_w"], layout["grid_h"]
        depot = layout["depot"]
        racks = layout["racks"]
        free = {(x, y) for x in range(w) for y in range(h)
                if (x, y) not in set(racks)} | {depot}
        warehouses.append({
            "warehouse_id": wh_id,
            "grid_w": w,
            "grid_h": h,
            "racks": json.dumps(racks),
            "depot": json.dumps(depot),
        })
        for _ in range(N_PICKLISTS_PER):
            n_items = int(rng.integers(PICKLIST_SIZE_RANGE[0], PICKLIST_SIZE_RANGE[1] + 1))
            n_items = min(n_items, len(racks))
            chosen_idx = rng.choice(len(racks), size=n_items, replace=False)
            items = [racks[i] for i in chosen_idx]
            pick_lists.append({
                "warehouse_id": wh_id,
                "pick_list_id": pick_id,
                "items": json.dumps(items),
            })
            nodes = [depot, *items]
            D = _pairwise(nodes, free, w, h)
            seq, total = best_route(D, n_items)
            route_xy = [nodes[i] for i in seq]
            opt_routes.append({
                "pick_list_id": pick_id,
                "route_seq": json.dumps(route_xy),
                "total_distance": int(total),
            })
            pick_id += 1

    wh_df = pd.DataFrame(warehouses)
    pl_df = pd.DataFrame(pick_lists)
    rt_df = pd.DataFrame(opt_routes)
    wh_df.to_parquet(PROCESSED / "warehouses.parquet", index=False)
    pl_df.to_parquet(PROCESSED / "pick_lists.parquet", index=False)
    rt_df.to_parquet(PROCESSED / "opt_routes.parquet", index=False)
    wh_df.to_csv(PROCESSED / "warehouses.csv", index=False)
    pl_df.to_csv(PROCESSED / "pick_lists.csv", index=False)
    rt_df.to_csv(PROCESSED / "opt_routes.csv", index=False)
    return wh_df, pl_df, rt_df


if __name__ == "__main__":
    wh, pl, rt = make_processed()
    print(f"warehouses: {len(wh):,}")
    print(f"pick lists: {len(pl):,}")
    print(f"opt routes: {len(rt):,}")
    print(rt.head())
