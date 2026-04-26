"""Light feature engineering used by tests + the RL state encoder."""
from __future__ import annotations

import json
from typing import Any

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


def parse_layout(row: pd.Series) -> dict[str, Any]:
    """Decode JSON columns from a warehouses-table row."""
    return {
        "warehouse_id": int(row["warehouse_id"]),
        "grid_w": int(row["grid_w"]),
        "grid_h": int(row["grid_h"]),
        "racks": [tuple(c) for c in json.loads(row["racks"])],
        "depot": tuple(json.loads(row["depot"])),
    }


def parse_pick_list(row: pd.Series) -> list[tuple[int, int]]:
    return [tuple(c) for c in json.loads(row["items"])]


def parse_route(row: pd.Series) -> list[tuple[int, int]]:
    return [tuple(c) for c in json.loads(row["route_seq"])]


def warehouse_features(wh_df: pd.DataFrame) -> pd.DataFrame:
    """Compute a small set of layout-level features for EDA / clustering."""
    feats = []
    for _, row in wh_df.iterrows():
        ly = parse_layout(row)
        cells = ly["grid_w"] * ly["grid_h"]
        rack_density = len(ly["racks"]) / max(cells, 1)
        feats.append({
            "warehouse_id": ly["warehouse_id"],
            "n_cells": cells,
            "n_racks": len(ly["racks"]),
            "rack_density": round(rack_density, 4),
            "depot_x": ly["depot"][0],
            "depot_y": ly["depot"][1],
        })
    return pd.DataFrame(feats)


def build_feature_pipeline() -> Pipeline:
    """sklearn pipeline used by tests + downstream similarity work."""
    NUMERIC = ["n_cells", "n_racks", "rack_density", "depot_x", "depot_y"]
    pre = ColumnTransformer(
        transformers=[("num", Pipeline(steps=[("scaler", StandardScaler())]), NUMERIC)]
    )
    return Pipeline(steps=[("pre", pre)])
