# Data Sources — #47 Warehouse Picker Routing RL

## Primary
| # | Source | URL | Use | License |
|---|--------|-----|-----|---------|
| 1 | Synthetic warehouse + pick-list generator | `src/warehouse_rl/data.py` | 1,000 layouts × 10 pick lists each + opt routes | MIT |

## Reference
| Source | URL | Use |
|--------|-----|-----|
| Lin-Kernighan (1973) | https://en.wikipedia.org/wiki/Lin%E2%80%93Kernighan_heuristic | 2-opt / 3-opt baseline |
| Google OR-Tools | https://developers.google.com/optimization/routing | Ground-truth comparison |
| Roodbergen & de Koster (2001) | https://www.sciencedirect.com/science/article/pii/S0377221700001751 | Order-picking routing literature |

## How to (re)generate
```bash
python -m warehouse_rl.data
```
