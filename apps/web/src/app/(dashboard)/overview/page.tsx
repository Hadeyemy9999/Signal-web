"use client";

import { useEffect, useState } from "react";

import { ApiError, api, type Summary } from "@/lib/api";

const PIPELINE = [
  {
    step: "1",
    title: "Market data arrives from Deriv",
    body: "Closed 1-minute candles for the eight instruments. Gaps, stale data or an outage pause evaluation instead of hiding it.",
    phase: "Phase 2 · next",
  },
  {
    step: "2",
    title: "The strategy evaluates closed candles",
    body: "EMA 15/50 crossover, one signal per crossing, 15-minute horizon. The engine and its tests already exist; backtest evidence is still required.",
    phase: "Phase 3 · engine built",
  },
  {
    step: "3",
    title: "Validation records or rejects the candidate",
    body: "Freshness, alignment, duplicates, approval stage, expiry and the global pause are checked. Rejections keep a reason code.",
    phase: "Phase 4",
  },
  {
    step: "4",
    title: "Alert goes out, outcome is recorded",
    body: "One Telegram message per signal; the 15-minute result is evaluated against the same data source afterwards.",
    phase: "Phases 5 and 4",
  },
];

const MODULES = [
  { name: "Market data (Deriv)", phase: "Phase 2" },
  { name: "Monitoring sessions", phase: "Phase 4" },
  { name: "Live signals", phase: "Phase 4" },
  { name: "Telegram alerts", phase: "Phase 5" },
  { name: "Analytics", phase: "Phase 6" },
];

function heartbeatLabel(value: string | null): string {
  if (!value) return "No heartbeat yet";
  const parsed = new Date(value);
  if (Number.isNaN(parsed.getTime())) return value;
  return `${parsed.toISOString().slice(11, 19)} UTC`;
}

export default function OverviewPage() {
  const [summary, setSummary] = useState<Summary | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let alive = true;
    api
      .summary()
      .then((data) => {
        if (alive) setSummary(data);
      })
      .catch((err: unknown) => {
        if (alive) setError(err instanceof ApiError ? err.message : "Could not load the summary.");
      });
    return () => {
      alive = false;
    };
  }, []);

  const system = summary?.system;

  return (
    <div className="mx-auto max-w-5xl">
      <header className="border-b border-rule pb-5">
        <h1 className="font-display text-3xl tracking-tight text-ink md:text-4xl">Overview</h1>
        <p className="mt-2 max-w-[62ch] text-[15px] leading-relaxed text-ink-soft">
          What the system knows about itself right now. Market monitoring has not started — the Deriv
          feed is connected in Phase 2.
        </p>
      </header>

      {error ? (
        <p role="alert" className="mt-6 rounded border border-warn/40 bg-warn/10 px-4 py-3 text-sm text-warn">
          {error}
        </p>
      ) : null}

      <section aria-label="System readings" className="mt-7 overflow-hidden rounded-md border border-rule">
        <dl className="grid grid-cols-1 gap-px bg-rule sm:grid-cols-2 lg:grid-cols-4">
          <Reading
            label="System status"
            value={system ? statusWord(system.status) : "…"}
            note={system ? `API version ${system.app_version}` : "Checking"}
          />
          <Reading
            label="Database"
            value={system ? (system.checks.database === "ok" ? "Reachable" : "Unreachable") : "…"}
            note="PostgreSQL, checked each request"
          />
          <Reading
            label="Worker"
            value={system ? workerWord(system.checks.worker) : "…"}
            note={system ? `Last heartbeat ${heartbeatLabel(system.worker_heartbeat_at)}` : "Waiting for the API"}
          />
          <Reading
            label="Last market data"
            value={system?.last_data_ts ? "Receiving" : "Not connected"}
            note="Deriv adapter arrives in Phase 2"
          />
        </dl>
      </section>

      <div className="mt-8 grid grid-cols-1 gap-8 lg:grid-cols-[minmax(0,1.5fr)_minmax(0,1fr)]">
        <section aria-labelledby="pipeline-heading">
          <h2 id="pipeline-heading" className="font-display text-xl text-ink">
            How a signal will move through the system
          </h2>
          <ol className="mt-4 border-t border-rule">
            {PIPELINE.map((item) => (
              <li key={item.step} className="grid grid-cols-[2rem_minmax(0,1fr)] gap-3 border-b border-rule py-4">
                <span className="font-mono text-sm text-cobalt" aria-hidden="true">
                  {item.step}
                </span>
                <div>
                  <div className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1">
                    <h3 className="text-[15px] font-medium text-ink">{item.title}</h3>
                    <span className="font-mono text-xs text-ink-soft">{item.phase}</span>
                  </div>
                  <p className="mt-1 max-w-[58ch] text-sm leading-relaxed text-ink-soft">{item.body}</p>
                </div>
              </li>
            ))}
          </ol>
        </section>

        <section aria-labelledby="modules-heading">
          <h2 id="modules-heading" className="font-display text-xl text-ink">
            Modules not built yet
          </h2>
          <p className="mt-1 text-sm text-ink-soft">
            Each one arrives in its own phase; none of them is simulated here.
          </p>
          <ul className="mt-4 border-t border-rule">
            {MODULES.map((module) => (
              <li
                key={module.name}
                className="flex items-baseline justify-between gap-4 border-b border-rule py-3 text-sm"
              >
                <span className="text-ink">{module.name}</span>
                <span className="font-mono text-xs text-ink-soft">{module.phase}</span>
              </li>
            ))}
          </ul>

          <div className="mt-6 rounded-md border border-cobalt/25 bg-cobalt/5 px-4 py-3">
            <p className="text-sm font-medium text-ink">Signal-only by design</p>
            <p className="mt-1 text-sm leading-relaxed text-ink-soft">
              This app never places trades, holds funds or asks for broker credentials.
            </p>
          </div>
        </section>
      </div>
    </div>
  );
}

function statusWord(status: string): string {
  switch (status) {
    case "healthy":
      return "Healthy";
    case "degraded":
      return "Degraded";
    case "paused":
      return "Paused";
    case "disconnected":
      return "Disconnected";
    default:
      return status;
  }
}

function workerWord(checks: string): string {
  if (checks === "ok") return "Alive";
  if (checks === "stale") return "Silent";
  return "Unknown";
}

function Reading({ label, value, note }: { label: string; value: string; note: string }) {
  return (
    <div className="bg-panel px-5 py-4">
      <dt className="text-xs font-medium text-ink-soft">{label}</dt>
      <dd className="mt-1 font-display text-2xl leading-tight text-ink">{value}</dd>
      <dd className="mt-1 text-xs leading-relaxed text-ink-soft">{note}</dd>
    </div>
  );
}
