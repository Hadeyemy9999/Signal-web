# Traceability Matrix — PLAN.md → This Pack

| PLAN.md section | Delivered in |
|---|---|
| §1 Product overview / non-goals / signal-only | [PRD.md](PRD.md) §1–3 |
| §2 Principles | PRD §6; [RELIABILITY.md](RELIABILITY.md); [SECURITY.md](SECURITY.md) |
| §3 Scope & expansion; provider-permission rule | PRD §3; [PROVIDER_ADAPTER_SPEC.md](PROVIDER_ADAPTER_SPEC.md) |
| §4 Users, workflow, signal lifecycle | PRD §2/§4; [SIGNAL_LIFECYCLE.md](SIGNAL_LIFECYCLE.md) |
| §5.1 Dashboard pages | PRD §5.1; [API_SPEC.md](API_SPEC.md) |
| §5.2 Market monitoring | PRD §5.2; PROVIDER_ADAPTER_SPEC |
| §5.3 Strategy configuration | PRD §5.3; [STRATEGY_SPEC_TEMPLATE.md](STRATEGY_SPEC_TEMPLATE.md) |
| §5.4 Signal validation | SIGNAL_LIFECYCLE §2 (reason codes) |
| §5.5 Notifications (Telegram/SMS) | [NOTIFICATION_SPEC.md](NOTIFICATION_SPEC.md) |
| §5.6 Outcome tracking; break-even note | PRD §5.6; SIGNAL_LIFECYCLE §4; [TESTING.md](TESTING.md) §2 |
| §6 Strategy research & testing stages | STRATEGY_SPEC_TEMPLATE §7; TESTING §2 |
| §7 Stack, components, modules, adapter, candle model | [ARCHITECTURE.md](ARCHITECTURE.md); PROVIDER_ADAPTER_SPEC §1–2 |
| §8 Data model | [DATABASE.md](DATABASE.md) |
| §9 API outline | [API_SPEC.md](API_SPEC.md) |
| §10 Message spec | NOTIFICATION_SPEC §2 |
| §11 Reliability & safety | [RELIABILITY.md](RELIABILITY.md) |
| §12 Security | [SECURITY.md](SECURITY.md) |
| §13 Deployment | [DEPLOYMENT.md](DEPLOYMENT.md); ARCHITECTURE §5 |
| §14 Roadmap Phases 0–8 | [DEVELOPMENT_PLAN.md](DEVELOPMENT_PLAN.md) |
| §15 Testing & acceptance | TESTING.md |
| §16 Repo structure | ARCHITECTURE §6 |
| §17 Agent instructions / first task | DEVELOPMENT_PLAN (working rules + gate) |
| §18 Open decisions | [DECISIONS.md](DECISIONS.md) D-01…D-12 |
| §19 MVP success definition | PRD §7; TESTING §3 |

**Coverage check:** every PLAN section maps to ≥1 supporting doc; no PLAN requirement dropped. Unresolved items are preserved as decisions, not silently filled.
