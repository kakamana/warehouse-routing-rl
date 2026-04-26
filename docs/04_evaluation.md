# Evaluation Plan — Warehouse Picker Routing RL

## 1. Held-out test
200 layouts × 10 pick lists = 2,000 routes.

## 2. Primary scorecard
| Solver | Mean distance | Median gap-to-opt | p95 latency | Solve rate |
|--------|--------------|-------------------|-------------|-----------|
| Greedy NN | – | – | – | 100% |
| 2-opt | – | – | – | 100% |
| OR-Tools-style heuristic | – | – | – | 100% |
| DQN | – | – | – | – |

## 3. Subgroup
- Pick-list size buckets: small (≤ 5), medium (6-10), large (11+).
- Layout size buckets: small (≤ 70 cells), medium (70-100), large (> 100).

## 4. Sensitivity
- Rack density {30%, 50%, 70%} of internal cells — measures topology stress.
- Depot position {corner, center, mid-aisle} — measures policy sensitivity to start.

## 5. Robustness
- Drop one item randomly mid-route → re-plan latency.
- Mask 10% of distance observations with noise → measure gap degradation.

## 6. Business impact simulation
On a 50-FTE warehouse at $25/hr × 8h × 250 days, a 10% reduction in walking time is ~$250k/year. Reported in `docs/04_evaluation.md` after backtest.

## 7. Deployment readiness checklist
- [ ] Median gap-to-optimal < 7% on test set
- [ ] p95 latency < 50 ms
- [ ] All routes returned by `/route` are feasible (no rack collisions)
- [ ] Model card filled (`mlops/model_card.md`)
- [ ] UI grid + route overlay live against API
