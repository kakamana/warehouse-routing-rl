from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_route_default():
    r = client.post("/route", json={
        "warehouse_id": 0,
        "pick_list": [[2, 1], [4, 1], [6, 3]],
    })
    assert r.status_code == 200
    body = r.json()
    assert body["total_distance"] >= body["optimal_distance"]
    assert body["gap_to_optimal_pct"] >= 0
    assert "decision_aid_disclaimer" in body
    # Route must start and end at the same cell (depot)
    assert body["route"][0] == body["route"][-1]


def test_solver_module():
    import numpy as np
    from warehouse_rl.models import solve_greedy_nn, solve_two_opt, solve_or_tools_like

    rng = np.random.default_rng(42)
    n = 6
    pts = rng.integers(0, 10, size=(n, 2))
    D = np.zeros((n, n), dtype=int)
    for i in range(n):
        for j in range(n):
            D[i, j] = int(abs(pts[i, 0] - pts[j, 0]) + abs(pts[i, 1] - pts[j, 1]))

    _, c1 = solve_greedy_nn(D)
    _, c2 = solve_two_opt(D)
    _, c3 = solve_or_tools_like(D)
    assert c2 <= c1, "2-opt should not be worse than greedy NN"
    assert c3 <= c2 + 1, "or-tools-style heuristic should match or beat 2-opt"


def test_data_module_smoke():
    """The full generator is heavy; we just exercise a tiny version of it."""
    from warehouse_rl.data import _make_layout, greedy_nn, two_opt
    import numpy as np

    rng = np.random.default_rng(0)
    layout = _make_layout(rng)
    assert "racks" in layout and "depot" in layout
    D = np.array([[0, 3, 5, 4], [3, 0, 2, 4], [5, 2, 0, 3], [4, 4, 3, 0]])
    seq, c = greedy_nn(D)
    seq2, c2 = two_opt(seq, D)
    assert c2 <= c
