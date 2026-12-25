"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useCallback, useEffect, useState, type ReactNode } from "react";

import { StatusPill } from "@/components/StatusPill";
import { ApiError, api, type Summary } from "@/lib/api";

const NAV = [
  { href: "/overview", label: "Overview" },
  { href: "/live-signals", label: "Live signals" },
  { href: "/markets", label: "Markets" },
  { href: "/strategies", label: "Strategies" },
  { href: "/history", label: "Signal history" },
  { href: "/analytics", label: "Analytics" },
  { href: "/settings", label: "Settings" },
];

const REFRESH_MS = 30_000;

export default function DashboardLayout({ children }: { children: ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const [ready, setReady] = useState(false);
  const [email, setEmail] = useState<string | null>(null);
  const [summary, setSummary] = useState<Summary | null>(null);

  const refreshSummary = useCallback(() => {
    api.summary().then(setSummary).catch(() => undefined);
  }, []);

  useEffect(() => {
    let alive = true;
    api
      .me()
      .then((me) => {
        if (!alive) return;
        setEmail(me.user.email);
        setReady(true);
      })
      .catch((err: unknown) => {
        if (!alive) return;
        if (err instanceof ApiError && err.status === 401) router.replace("/login");
      });
    return () => {
      alive = false;
    };
  }, [router]);

  useEffect(() => {
    if (!ready) return;
    refreshSummary();
    const timer = window.setInterval(refreshSummary, REFRESH_MS);
    return () => window.clearInterval(timer);
  }, [ready, refreshSummary]);

  async function signOut() {
    try {
      await api.logout();
    } catch {
      // Session may already be gone; leaving the dashboard is still correct.
    }
    router.replace("/login");
    router.refresh();
  }

  if (!ready) {
    return (
      <div className="chart-field grid min-h-screen place-items-center text-sm text-ink-soft">
        Checking access…
      </div>
    );
  }

  return (
    <div className="grid min-h-screen grid-cols-1 md:grid-cols-[236px_1fr]">
      <aside className="rail flex flex-col bg-rail text-rail-soft md:min-h-screen">
        <div className="px-5 pb-2 pt-5">
          <Link href="/overview" className="font-display text-2xl tracking-tight text-[#f1f5f2]">
            Signal Desk
          </Link>
          <p className="mt-1 text-xs text-rail-soft">Monitoring console</p>
        </div>

        <nav aria-label="Sections" className="flex gap-1 overflow-x-auto px-3 pb-3 md:flex-col md:gap-0.5 md:pb-0">
          {NAV.map((item) => {
            const active = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                aria-current={active ? "page" : undefined}
                className={[
                  "shrink-0 rounded px-3 py-2 text-sm transition-colors",
                  active
                    ? "bg-white/10 font-medium text-[#f1f5f2]"
                    : "text-rail-soft hover:bg-white/5 hover:text-[#f1f5f2]",
                ].join(" ")}
              >
                {item.label}
              </Link>
            );
          })}
        </nav>

        <p className="mt-auto hidden px-5 pb-6 pt-8 text-xs leading-relaxed text-rail-soft/80 md:block">
          Signals are informational and never place a trade. You make every decision yourself.
        </p>
      </aside>

      <div className="flex min-w-0 flex-col">
        <header className="flex items-center justify-between gap-3 border-b border-rule bg-panel/90 px-5 py-3 md:px-8">
          <span className="min-w-0 truncate text-sm text-ink-soft">{email}</span>
          <div className="flex shrink-0 items-center gap-3">
            <StatusPill status={summary?.system.status ?? null} />
            <button
              type="button"
              onClick={signOut}
              className="rounded border border-rule px-3 py-1.5 text-sm text-ink hover:bg-paper"
            >
              Sign out
            </button>
          </div>
        </header>

        <main className="chart-field flex-1 px-5 py-7 md:px-10 md:py-9">{children}</main>
      </div>
    </div>
  );
}
