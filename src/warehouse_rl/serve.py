"""Inference for the API.

Returns a route, total_distance, and gap_to_optimal_pct for a given
warehouse_id + pick_list. The OR-Tools-style heuristic is the default
solver; a trained DQN policy can be plugged in later.
"""
from __future__ import annotations

import json
from functools import lru_cache
from typing import Any

import numpy as np
import pandas as pd

from . import models
from .data import _pairwise, PROCESSED


@lru_cache(maxsize=1)
def _load_panels() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    if not (PROCESSED / "warehouses.parquet").exists():
        from .data import make_processed
        return make_processed()
    return (
        pd.read_parquet(PROCESSED / "warehouses.parquet"),
        pd.read_parquet(PROCESSED / "pick_lists.parquet"),
        pd.read_parquet(PROCESSED / "opt_routes.parquet"),
    )


def route_pick_list(warehouse_id: int,
                    pick_list: list[tuple[int, int]]) -> dict[str, Any]:
    """Solve the pick-list with the OR-Tools-style heuristic.

    Returns a dict with the route, total_distance, and gap_to_optimal_pct
    computed against the precomputed optimal route if available.
    """
    wh_df, pl_df, rt_df = _load_panels()
    wh_row = wh_df[wh_df["warehouse_id"] == warehouse_id]
    if wh_row.empty:
        raise ValueError(f"unknown warehouse_id: {warehouse_id}")
    wh_row = wh_row.iloc[0]
    w = int(wh_row["grid_w"])
    h = int(wh_row["grid_h"])
    racks = [tuple(c) for c in json.loads(wh_row["racks"])]
    depot = tuple(json.loads(wh_row["depot"]))
    rack_set = set(racks)
    free = {(x, y) for x in range(w) for y in range(h) if (x, y) not in rack_set} | {depot}

    pick_list = [tuple(p) for p in pick_list]
    nodes = [depot, *pick_list]
    D = _pairwise(nodes, free, w, h)
    seq, cost = models.solve_or_tools_like(D)

    # Compute gap-to-optimal if the (warehouse_id, pick_list) is in our
    # precomputed table; otherwise solve a brute-force small TSP for ground truth.
    opt_cost = None
    matches = pl_df[pl_df["warehouse_id"] == warehouse_id]
    for _, prow in matches.iterrows():
        if [tuple(c) for c in json.loads(prow["items"])] == pick_list:
            opt_row = rt_df[rt_df["pick_list_id"] == int(prow["pick_list_id"])]
            if not opt_row.empty:
                opt_cost = int(opt_row.iloc[0]["total_distance"])
                break
    if opt_cost is None:
        # Solve from scratch
        from .data import best_route
        _, opt_cost = best_route(D, len(pick_list))

    gap = (cost - opt_cost) / max(opt_cost, 1) * 100.0
    route_xy = [nodes[i] for i in seq]
    return dict(
        route=[list(p) for p in route_xy],
        total_distance=int(cost),
        optimal_distance=int(opt_cost),
        gap_to_optimal_pct=round(float(gap), 3),
    )
