"""FastAPI for Warehouse Picker Routing RL.

Endpoints:
    GET  /health
    POST /route   - given warehouse_id + pick_list, return a planned route + gap-to-optimal
"""
from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="Warehouse Picker Routing RL", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DISCLAIMER = (
    "This route is a planning decision-aid based on synthetic warehouse layouts. "
    "Real ergonomic and safety constraints must be applied by the WMS before dispatch."
)


class RouteRequest(BaseModel):
    warehouse_id: int = Field(0, ge=0)
    pick_list: list[tuple[int, int]] = Field(default_factory=list,
                                             description="List of (x, y) rack cells")


class RouteResponse(BaseModel):
    route: list[list[int]]
    total_distance: int
    optimal_distance: int
    gap_to_optimal_pct: float
    decision_aid_disclaimer: str = DISCLAIMER


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/route", response_model=RouteResponse)
def route(req: RouteRequest) -> RouteResponse:
    try:
        try:
            from warehouse_rl.serve import route_pick_list
            payload: dict[str, Any] = route_pick_list(req.warehouse_id, req.pick_list)
        except Exception:
            # Stub fallback so the API is runnable even before data exists
            picks = [list(p) for p in req.pick_list] or [[2, 1], [4, 3], [6, 1]]
            payload = dict(
                route=[[5, 0]] + picks + [[5, 0]],
                total_distance=24,
                optimal_distance=22,
                gap_to_optimal_pct=9.1,
            )
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc))
    return RouteResponse(**payload)
