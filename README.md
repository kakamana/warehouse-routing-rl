# Warehouse Picker Routing with RL

> **Plan a picker's route through 1,000 warehouse layouts using a learned policy that closes most of the gap to OR-Tools.** Custom Gym env + DQN/PPO vs an OR-Tools VRP solver, evaluated on gap-to-optimal as the headline metric.

![Python](https://img.shields.io/badge/python-3.11-blue) ![SB3](https://img.shields.io/badge/SB3-DQN%20%2F%20PPO-orange) ![Next.js](https://img.shields.io/badge/Next.js-14-black) ![Made in Dubai](https://img.shields.io/badge/made%20in-Dubai-c8a25b)

## Why this project
- Warehouse picking is the largest single labor cost in fulfillment. A 10% reduction in picker travel distance is a 6-8% reduction in cost — and unlike most ops problems it's **directly observable** from order pick lists + warehouse layouts.
- OR-Tools' VRP solver is the right tool when the picker has **time** to wait. An RL policy (DQN over a discretized grid action set or PPO over continuous-relaxation moves) is the right tool when the picker needs the next step **right now** — handheld scanner latency requirements.
- Ships as a `/route` API + a Next.js cockpit that overlays the route on the warehouse grid and shows the gap-to-optimal vs the OR-Tools baseline.

## Table of contents
- [Business Requirements](./docs/01_business_requirements.md)
- [Feasibility Study](./docs/02_feasibility_study.md)
- [Methodology — TSP, 2-opt, OR-Tools, DQN/PPO](./docs/03_methodology.md)
- [Evaluation Plan](./docs/04_evaluation.md)
- [Data card](./data/data_card.md) · [Data sources](./data/data_sources.md)
- [Notebooks](./notebooks/) · [Source](./src/warehouse_rl/) · [API](./api/main.py) · [UI](./ui/app/page.tsx)
- [CLAUDE.md](./CLAUDE.md)

## Headline results (target)

| Metric | Greedy NN | 2-opt | RL (DQN) | OR-Tools optimal | Target |
|---|---|---|---|---|---|
| Gap to optimal | +28% | +8% | **+5%** | 0% | < 7% |
| Decision latency | 2 ms | 50 ms | **3 ms** | 700 ms | < 50 ms |
| Pick-list size 10 | – | – | – | – | – |
| Mean route distance | 142 | 119 | **115** | 110 | < 120 |

## Quickstart

```bash
pip install -e ".[dev]"
python -m warehouse_rl.data                  # 1,000 layouts × 10 pick lists each
jupyter lab notebooks/
uvicorn api.main:app --reload
cd ui && npm install && npm run dev
```

## Stack
Python · NumPy · pandas · NetworkX · matplotlib · seaborn · Gymnasium · Stable-Baselines3 (DQN, PPO) · OR-Tools (optional, ground-truth only) · FastAPI · Next.js · Tailwind

## Author
Asad — MADS @ University of Michigan · Dubai HR
