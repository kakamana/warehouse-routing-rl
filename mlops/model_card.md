# Model Card — Warehouse Picker Routing RL

## Intended use
Decision-aid that proposes a picker route for a given warehouse and pick list. **Not a substitute for ergonomic, safety, or batching constraints applied by the WMS before dispatch.**

## Training data
Synthetic 1,000 layouts × 10 pick lists each, with optimal routes precomputed (brute-force ≤ 8 items, NN + 2-opt + Or-opt for larger lists). Reproducible from `seed=42`.

## Model family
- **Greedy nearest-neighbor** — baseline.
- **2-opt local search**.
- **OR-Tools-style heuristic** (NN + 2-opt + Or-opt, pure Python) — Dataiku-friendly notebook fallback and current production solver.
- **DQN** on a custom Gymnasium env (`src/warehouse_rl/env.py`) — production track for the latency-critical use case.

## Metrics (held-out, target)
| Metric | Target |
|--------|--------|
| Median gap-to-optimal | < 7% |
| API p95 latency | < 50 ms |
| Solve rate | 100% |

## Limitations
- Manhattan-grid-only; real-world WMS uses curved aisles and cross-aisles.
- Single-picker, single-depot; no batching, no capacity.
- Optimal ground-truth only for lists ≤ 8 items; larger lists use a strong heuristic as proxy ground truth.

## Ethical considerations
- Disclaimer returned with every API response.
- The system optimizes routes, not workers — no per-worker speed scoring is exposed.
