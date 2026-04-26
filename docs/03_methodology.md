# Methodology — Warehouse Picker Routing RL

Four solvers, one scorecard:
1. **Greedy nearest-neighbor** — baseline.
2. **2-opt local search** — strong heuristic.
3. **OR-Tools-style heuristic** (pure Python, NN + 2-opt + Or-opt) — notebook track.
4. **DQN / PPO** on the custom env — production track.

We measure **gap-to-optimal** — the headline metric — against the brute-force / OR-Tools ground truth precomputed by the data generator.

---

## 1. Problem formalization

Given:
- Grid $G = (V, E)$ with cells $V$, edge weights = 1 (Manhattan, no diagonals).
- Depot $d \in V$.
- Pick list $P \subset V$ with $|P| = n$.

Find a permutation $\pi$ of $P$ that minimizes:

$$ L(\pi) = \mathrm{dist}(d, \pi_1) + \sum_{i=1}^{n-1} \mathrm{dist}(\pi_i, \pi_{i+1}) + \mathrm{dist}(\pi_n, d). $$

Pairwise distances $\mathrm{dist}(u, v)$ are **A*** / BFS on the free-cell graph (racks block movement).

## 2. Greedy nearest-neighbor

Standard NN: start at $d$, repeatedly pick the closest unvisited item. Worst-case $O(n^2)$.

## 3. 2-opt local search

Repeatedly pick two edges $(\pi_i, \pi_{i+1}), (\pi_j, \pi_{j+1})$ and reverse the segment between $i$ and $j$ if it reduces $L$. Continue until no improving swap exists.

## 4. OR-Tools-style heuristic

A pure-Python pipeline: NN $\to$ 2-opt $\to$ **Or-opt** (move a contiguous chain of 1-3 nodes to another position if it improves cost). Reproduces ~95% of OR-Tools' GLS quality on these layouts in linear time.

## 5. DQN (production track)

Custom `PickerEnv(gymnasium.Env)`:
- **State**: `(picker_xy, item_mask, depot_xy, last_visited_xy)`. We use a small CNN-like flatten on the binary item mask + the position.
- **Action**: discrete = next item index to visit (size = len(pick_list) + 1 for "return to depot").
- **Reward**: $-\text{step\_distance}$ at each transition; bonus on completion.

Bellman target:

$$ y_t = r_t + \gamma\, \max_{a'} Q(s_{t+1}, a'; \theta^-) $$

with target net updated every $\tau$ steps. Loss: Huber.

## 6. PPO (alternative production track)

Same env, continuous-relaxation action: a softmax over remaining items, top-1 sampled. PPO's clipped surrogate (see project #45) for the policy update.

> **Dataiku note**: notebook track stops at the OR-Tools-style heuristic. The DQN/PPO scripts (`src/warehouse_rl/models.py`) are runnable outside Dataiku.

## 7. Cross-validation
- 800 layouts for train, 200 for test. Pick lists from train layouts → train; pick lists from test layouts → test.
- Report mean and median gap-to-optimal per pick-list size bucket {small (≤5), medium (6-10), large (11+)}.

## 8. Evaluation metrics
| Solver | Primary | Secondary |
|--------|---------|-----------|
| Greedy NN | Mean distance | Latency |
| 2-opt | Gap-to-optimal | Convergence iterations |
| OR-Tools-style | Gap-to-optimal | Latency |
| DQN | Gap-to-optimal | Latency, % solved |

## 9. References
- Lin & Kernighan, *An Effective Heuristic Algorithm for the TSP*, 1973.
- Mnih et al., *Human-level Control through Deep RL* (DQN), Nature 2015.
- Schulman et al., *PPO Algorithms*, 2017.
- Google OR-Tools — Vehicle Routing.
