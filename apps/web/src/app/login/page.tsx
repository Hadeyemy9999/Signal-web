"use client";

import { useRouter } from "next/navigation";
import { useState, type FormEvent } from "react";

import { ApiError, api } from "@/lib/api";

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPending(true);
    setError(null);
    try {
      await api.login(email, password);
      router.replace("/overview");
      router.refresh();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Sign-in failed. Try again.");
      setPending(false);
    }
  }

  return (
    <main className="chart-field grid min-h-screen place-items-center px-4 py-10">
      <div className="w-full max-w-sm">
        <div className="rounded-md border border-rule bg-panel p-7">
          <p className="font-mono text-xs text-ink-soft">Personal monitoring console</p>
          <h1 className="mt-1 font-display text-3xl tracking-tight text-ink">Signal Desk</h1>
          <p className="mt-2 text-sm leading-relaxed text-ink-soft">
            Sign in as the owner. Alerts are informational; no trade is ever placed from here.
          </p>

          <form onSubmit={onSubmit} className="mt-6 space-y-4">
            <div>
              <label htmlFor="email" className="block text-sm font-medium text-ink">
                Email
              </label>
              <input
                id="email"
                name="email"
                type="email"
                autoComplete="username"
                required
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                className="mt-1 w-full rounded border border-rule bg-white px-3 py-2 text-[15px] text-ink placeholder:text-ink-soft/60"
                placeholder="you@example.com"
              />
            </div>
            <div>
              <label htmlFor="password" className="block text-sm font-medium text-ink">
                Password
              </label>
              <input
                id="password"
                name="password"
                type="password"
                autoComplete="current-password"
                required
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                className="mt-1 w-full rounded border border-rule bg-white px-3 py-2 text-[15px] text-ink"
              />
            </div>

            {error ? (
              <p role="alert" className="rounded border border-warn/40 bg-warn/10 px-3 py-2 text-sm text-warn">
                {error}
              </p>
            ) : null}

            <button
              type="submit"
              disabled={pending}
              className="w-full rounded bg-cobalt px-4 py-2.5 text-sm font-medium text-white hover:bg-cobalt/90 disabled:cursor-not-allowed disabled:opacity-60"
            >
              {pending ? "Signing in…" : "Sign in"}
            </button>
          </form>
        </div>
        <p className="mt-4 px-1 text-xs leading-relaxed text-ink-soft">
          Owner access only. Sessions expire after 12 hours.
        </p>
      </div>
    </main>
  );
}
