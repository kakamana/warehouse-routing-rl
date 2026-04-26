# Business Requirements — Warehouse Picker Routing RL

## 1. Problem Statement
A picker walks ~12 km per shift in a typical fulfillment-center aisle layout. Most of that distance is back-tracking caused by **greedy** "nearest item" routes proposed by the WMS. A better route — one that respects aisle geometry — cuts mean route distance 15-25%. The goal is a **decision-aid that proposes the next-step or full pick-route** with **gap-to-optimal < 7%** vs OR-Tools VRP, and **decision latency < 50 ms** so it works on a handheld scanner.

## 2. Stakeholders
| Role | Interest | Success criterion |
|------|----------|-------------------|
| Fulfillment ops manager | Lower picker hours | -10% mean route distance |
| Picker | Less walking, less back-track | Subjective: route makes geometric sense |
| WMS engineering | Drop-in replacement for current router | Same input, latency < 50 ms |
| Continuous improvement | Audit-ready benchmark | Per-pick-list gap-to-optimal logged |

## 3. Business Objectives
1. Achieve **gap-to-optimal < 7%** on held-out pick lists.
2. Keep **decision latency < 50 ms** on the API.
3. Beat the baseline **greedy nearest-neighbor** by ≥ 15% mean route distance.
4. Match **2-opt local-search** on small lists; beat it on larger lists (≥ 15 items).

## 4. KPIs
| KPI | Definition | Target | Baseline |
|-----|-----------|--------|----------|
| Mean route distance | mean(distance) over test set | ≤ 120 grid units | 142 (greedy NN) |
| Gap to optimal | (route - optimal) / optimal | < 7% | 28% (greedy) |
| API p95 latency | end-to-end | < 50 ms | n/a |
| Solve rate | % of pick lists solved | 100% | 100% |

## 5. Scope
**In scope:** rectangular grid layouts, single picker, single depot, items pickable from any cell that contains a rack. Pick lists of size 3-30.
**Out of scope:** multi-picker (VRP), capacity-limited carts (CVRP), dynamic re-routing mid-shift.

## 6. Constraints & Assumptions
- Distance metric: Manhattan grid (no diagonal moves through racks).
- Picker starts and ends at depot.
- All items in the pick list are guaranteed in stock at the assigned rack location.
- Layout is known and static for the shift.

## 7. Risks
| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| RL fails on rare large pick lists (>20) | Medium | Medium | Fall back to OR-Tools when n > 20 |
| OR-Tools dependency increases install footprint | Low | Low | OR-Tools is `dev` extra; ground truth precomputed in data/ |
| Layout obstacle topology breaks A* assumption | Low | High | A* uses a free-cell graph; tested per layout |

## 8. Timeline
- **Week 1** — synthetic layout + pick-list generator + EDA
- **Week 2** — greedy NN, 2-opt, OR-Tools-style heuristic baseline
- **Week 3** — DQN (and/or PPO) on the custom env
- **Week 4** — API, UI, model card
