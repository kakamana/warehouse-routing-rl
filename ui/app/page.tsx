"use client";

import { useState } from "react";

const API = process.env.NEXT_PUBLIC_API ?? "http://localhost:8000";

type RouteResponse = {
  route: number[][];
  total_distance: number;
  optimal_distance: number;
  gap_to_optimal_pct: number;
  decision_aid_disclaimer: string;
};

const DEFAULT_PICKS = "[[2,1],[4,1],[6,3],[3,3],[5,5]]";

export default function Home() {
  const [warehouseId, setWarehouseId] = useState(0);
  const [picksJson, setPicksJson] = useState(DEFAULT_PICKS);
  const [resp, setResp] = useState<RouteResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState<string | null>(null);

  async function run() {
    setLoading(true); setErr(null);
    try {
      const picks = JSON.parse(picksJson);
      const res = await fetch(`${API}/route`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ warehouse_id: warehouseId, pick_list: picks }),
      });
      setResp(await res.json());
    } catch (e: any) {
      setErr(e?.message ?? "request failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen p-8 max-w-4xl mx-auto">
      <h1 className="text-3xl font-bold">Warehouse Routing Cockpit</h1>
      <p className="opacity-70 mb-6">
        Pick a warehouse, paste a list of (x, y) rack cells, and compare the planned route to OR-Tools optimal.
      </p>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-6">
        <Field label="Warehouse ID">
          <input type="number" value={warehouseId}
                 onChange={(e) => setWarehouseId(parseInt(e.target.value || "0"))}
                 className="w-full border rounded px-2 py-1 font-mono" />
        </Field>
        <Field label="Pick list (JSON)">
          <input value={picksJson}
                 onChange={(e) => setPicksJson(e.target.value)}
                 className="w-full border rounded px-2 py-1 font-mono text-xs" />
        </Field>
      </div>

      <button onClick={run} disabled={loading}
              className="rounded-xl px-4 py-2 bg-black text-white disabled:opacity-50">
        {loading ? "Routing..." : "Plan route"}
      </button>

      {err && <p className="mt-4 text-red-700 text-sm">{err}</p>}

      {resp && (
        <>
          <div className="mt-8 grid grid-cols-3 gap-4">
            <Stat label="Total distance" value={String(resp.total_distance)} />
            <Stat label="Optimal" value={String(resp.optimal_distance)} />
            <Stat label="Gap to optimal" value={resp.gap_to_optimal_pct.toFixed(1) + "%"} />
          </div>

          <div className="mt-6 grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="rounded-2xl border p-4">
              <div className="text-xs uppercase opacity-60 mb-2">Route overlay</div>
              <Grid route={resp.route} />
            </div>
            <div className="rounded-2xl border p-4">
              <div className="text-xs uppercase opacity-60 mb-2">Gap-to-optimal indicator</div>
              <GapBar pct={resp.gap_to_optimal_pct} />
              <p className="mt-3 text-sm opacity-70">
                Target: &lt; 7% (production gate). Lower bar = better route.
              </p>
            </div>
          </div>

          <p className="mt-6 text-xs opacity-60 italic">{resp.decision_aid_disclaimer}</p>
        </>
      )}
    </main>
  );
}

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div className="rounded-2xl border p-3">
      <div className="text-xs uppercase tracking-wide opacity-60 mb-2">{label}</div>
      {children}
    </div>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-2xl border p-4">
      <div className="text-xs uppercase tracking-wide opacity-60">{label}</div>
      <div className="text-2xl font-semibold mt-1">{value}</div>
    </div>
  );
}

function Grid({ route }: { route: number[][] }) {
  if (!route?.length) return <div className="text-xs opacity-60">no route</div>;
  const xs = route.map(([x]) => x);
  const ys = route.map(([, y]) => y);
  const w = Math.max(...xs) + 2;
  const h = Math.max(...ys) + 2;
  const SZ = 24;
  return (
    <svg viewBox={`-1 -1 ${w + 1} ${h + 1}`} className="w-full max-w-md mx-auto"
         style={{ background: "#f6f6f6" }}>
      {Array.from({ length: w }).map((_, x) =>
        Array.from({ length: h }).map((_, y) => (
          <rect key={`${x}-${y}`} x={x} y={y} width={1} height={1}
                fill="white" stroke="#eee" strokeWidth={0.05} />
        ))
      )}
      {route.map(([x, y], i) => (
        <circle key={i} cx={x + 0.5} cy={y + 0.5} r={0.18}
                fill={i === 0 || i === route.length - 1 ? "#16a34a" : "#1f77b4"} />
      ))}
      {route.slice(0, -1).map(([x1, y1], i) => {
        const [x2, y2] = route[i + 1];
        return (
          <line key={`l-${i}`} x1={x1 + 0.5} y1={y1 + 0.5} x2={x2 + 0.5} y2={y2 + 0.5}
                stroke="#d62728" strokeWidth={0.06} />
        );
      })}
    </svg>
  );
}

function GapBar({ pct }: { pct: number }) {
  const clamped = Math.min(50, Math.max(0, pct));
  const color = pct < 7 ? "#16a34a" : (pct < 15 ? "#f59e0b" : "#dc2626");
  return (
    <div>
      <div className="h-6 w-full bg-gray-100 rounded">
        <div className="h-6 rounded" style={{ width: `${(clamped / 30) * 100}%`, background: color }} />
      </div>
      <div className="mt-2 text-2xl font-semibold">{pct.toFixed(1)}%</div>
    </div>
  );
}
