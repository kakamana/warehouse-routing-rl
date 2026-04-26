# Feasibility Study — Warehouse Picker Routing RL

## 1. Data feasibility
- **Synthetic layouts** (`src/warehouse_rl/data.py`): 1,000 rectangular grids of size 8x6 to 14x10, with 4-7 aisles of racks; one depot cell per layout.
- **Pick lists**: 10 lists per layout; sizes drawn uniformly from {3, ..., 12}; items uniformly from rack cells.
- **Optimal routes**: precomputed via a brute-force TSP on small lists (n ≤ 8) and a strong 2-opt + Or-opt heuristic on larger lists. With 1,000 layouts × 10 lists = **10,000 routes** as ground truth (≥ 10k rows in long format including the route step rows).
- All distances are pairwise A* (BFS in this case since the grid has uniform cost) on the free-cell graph — handles racks blocking aisles correctly.

## 2. Technical feasibility
- **Algorithmic shortlist**
  - Greedy nearest-neighbor — fastest baseline.
  - 2-opt local search — strong, deterministic.
  - OR-Tools-style heuristic (Christofides-like nearest-neighbor + 2-opt + Or-opt) implemented in pure Python — Dataiku-friendly.
  - DQN on a discretized step-action env (production track).
  - PPO on the same env with continuous-relaxation moves (production track).
- **Compute**: ground-truth precomputation < 5 minutes; DQN training ≤ 15 min CPU.
- **Serving**: FastAPI loads layouts + ground-truth + (optional) DQN policy; returns route + gap.

## 3. Economic feasibility
| Line item | Monthly cost |
|-----------|--------------|
| 1× small container (CPU) | ~$8 |
| Storage | ~$1 |
| **Total** | **~$9 / mo** |

A 10% picker-hours saving on a 50-FTE warehouse at $25/hr is ~$5k/week — three orders of magnitude above hosting.

## 4. Operational feasibility
- **Retraining**: weekly on the layout/pick-list distribution that's actually being used.
- **Monitoring**: per-pick-list realized distance vs proposed; gap-to-optimal histogram.
- **Human-in-the-loop**: picker can deviate; the WMS logs both routes for diagnostics.

## 5. Ethical / legal feasibility
- No PII. No worker-tracking interpretation — the system optimizes routes, not workers.
- Model card flags that **route shorter ≠ shift faster**: physical, ergonomic, and break factors are out of scope.

## 6. Recommendation
**Go.** Greedy + 2-opt are strong baselines; OR-Tools provides clean ground truth; the RL story is honest (latency-vs-quality tradeoff).
