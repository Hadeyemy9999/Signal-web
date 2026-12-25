# Security Specification — Trading Signal Intelligence App

> **Source:** `PLAN.md` §12 · Owner-only personal app, but treated as internet-facing.

## Rules
1. **Secrets** (provider keys, Telegram token, SMS key, DB creds, session secret) only in env/secrets-manager; `.env` git-ignored; never in source, DB columns, logs, or error responses. DB stores *references* only (`config_ref`/`destination_ref`); phone numbers masked everywhere (`+234•••1234`).
2. **Never** request/store broker passwords, withdrawal credentials, or trading-account access. No funds/payment handling. (Signal-only = smaller blast radius — keep it that way.)
3. **Auth:** dashboard requires login (session cookie, `HttpOnly; Secure; SameSite=Lax`, CSRF token on mutations); owner role gates admin (kill-switch, provider/strategy approval, channel config). Rate-limit login + API (429).
4. **Transport:** HTTPS in production (proxy), HSTS; cookies secure-only outside localhost dev.
5. **Input:** Pydantic validation on all API input; parameterised queries (SQLAlchemy); sanitise provider payloads before storage/logging; redact secrets/phones from logs via filter + CI grep test.
6. **DB:** least-privilege app user (no SUPERUSER, no DROP on prod role split if feasible); encrypted backups.
7. **Deps:** lockfiles pinned; `pip-audit`/`npm audit` in CI; Dependabot/Renovate weekly.
8. **Audit:** log auth events, config changes, approvals, kill-switch, notification config — append-only `audit_logs`.

## Threat notes
Telegram token leak ⇒ rotate via BotFather + revoke sessions. VPS compromise ⇒ rotate all secrets, restore from backup, review `audit_logs`. Public exposure of `/api/health` is acceptable (no secrets in payload) — everything else authenticated.
