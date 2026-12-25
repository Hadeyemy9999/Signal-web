/**
 * Client-side API helpers. All calls go to same-origin /api/* and are
 * proxied to the FastAPI service by src/app/api/[...path]/route.ts, so the
 * session cookie stays first-party in development and production.
 */

export type HealthStatus = "healthy" | "degraded" | "disconnected" | "paused";

export interface Health {
  status: HealthStatus;
  checks: { database: string; worker: string };
  worker_heartbeat_at: string | null;
  last_data_ts: string | null;
  version: string;
}

export interface User {
  id: string;
  email: string;
  timezone: string;
  preferences: Record<string, unknown>;
}

export interface MeResponse {
  user: User;
  csrf: string;
}

export interface Summary {
  system: {
    status: HealthStatus;
    checks: { database: string; worker: string };
    worker_heartbeat_at: string | null;
    last_data_ts: string | null;
    app_version: string;
  };
  monitoring: { available: boolean; state: string };
  markets: { available: boolean; configured: number };
  signals: { available: boolean; total: number; last_24h: number };
  recent_signals: unknown[];
  user: { timezone: string };
}

export class ApiError extends Error {
  status: number;
  code: string;

  constructor(status: number, code: string, message: string) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
  }
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  let response: Response;
  try {
    response = await fetch(path, {
      credentials: "include",
      cache: "no-store",
      ...init,
      headers: { Accept: "application/json", ...(init.headers ?? {}) },
    });
  } catch {
    throw new ApiError(0, "network_error", "Could not reach the API. Check that the server is running.");
  }

  let body: unknown = null;
  try {
    body = await response.json();
  } catch {
    body = null;
  }

  if (!response.ok) {
    const error = (body as { error?: { code?: string; message?: string } } | null)?.error;
    throw new ApiError(
      response.status,
      error?.code ?? "request_failed",
      error?.message ?? `Request failed with status ${response.status}.`,
    );
  }
  return body as T;
}

// CSRF token of the current session, learned from /auth/me or /auth/login.
let csrfToken: string | null = null;

export function rememberCsrf(token: string | null): void {
  csrfToken = token;
}

function postJson<T>(path: string, payload: unknown, withCsrf: boolean): Promise<T> {
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  if (withCsrf && csrfToken) headers["X-CSRF-Token"] = csrfToken;
  return request<T>(path, { method: "POST", headers, body: JSON.stringify(payload) });
}

export const api = {
  async login(email: string, password: string): Promise<MeResponse> {
    const result = await postJson<MeResponse>("/api/auth/login", { email, password }, false);
    rememberCsrf(result.csrf);
    return result;
  },

  async me(): Promise<MeResponse> {
    const result = await request<MeResponse>("/api/auth/me");
    rememberCsrf(result.csrf);
    return result;
  },

  logout(): Promise<{ ok: boolean }> {
    return postJson<{ ok: boolean }>("/api/auth/logout", {}, true).finally(() => rememberCsrf(null));
  },

  summary(): Promise<Summary> {
    return request<Summary>("/api/dashboard/summary");
  },
};
