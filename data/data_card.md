# Data Card — #47 Warehouse Picker Routing RL

## Dataset composition
| Layer | Source | Rows × cols | Purpose |
|-------|--------|-------------|---------|
| Warehouses | `src/warehouse_rl/data.py` | 1,000 rows | Per-layout: grid_w, grid_h, racks, depot |
| Pick lists | `src/warehouse_rl/data.py` | 10,000 rows | 10 lists per layout × 1,000 layouts |
| Optimal routes | `src/warehouse_rl/data.py` | 10,000 rows | Step-sequence + total_distance per pick list |

Total ≥ **21,000 rows**; including step rows (a 10-item pick list has 11 step rows), the long-format files exceed **80,000 rows**.

## Schema

### `warehouses.parquet`
| Column | Type | Description |
|--------|------|-------------|
| `warehouse_id` | int | 0..999 |
| `grid_w` | int | Width in cells |
| `grid_h` | int | Height in cells |
| `racks` | str | JSON list of `(x, y)` rack cells |
| `depot` | str | JSON `(x, y)` depot cell |

### `pick_lists.parquet`
| Column | Type | Description |
|--------|------|-------------|
| `warehouse_id` | int | FK |
| `pick_list_id` | int | Unique within warehouse |
| `items` | str | JSON list of `(x, y)` rack cells |

### `opt_routes.parquet`
| Column | Type | Description |
|--------|------|-------------|
| `pick_list_id` | int | FK |
| `route_seq` | str | JSON list of `(x, y)` cells in visit order |
| `total_distance` | int | Manhattan distance summed along route |

## Generation
- Each layout has a depot in the bottom row, racks placed in alternating rows to form aisles.
- Pick lists drawn uniformly from rack cells, list-size in {3, ..., 12}.
- For lists with $n \le 8$, optimal route is brute-force enumeration; otherwise, NN + 2-opt + Or-opt.

## PII
None. Synthetic.

## Splits
- Train: warehouses 0-799.
- Test: warehouses 800-999.

## Reproducing
```bash
python -m warehouse_rl.data
```

## Licensing
Code MIT; data synthetic.
