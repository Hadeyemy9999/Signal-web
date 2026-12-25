# Provider Adapter Specification — Trading Signal Intelligence App

> **Source:** `PLAN.md` §3, §7.4–7.5, §5.2 · **Provider not yet selected (D-02)** — this spec defines the contract any chosen provider must satisfy. Verify official documented access, permissions, rate limits, licensing & ToS before coding (§3, §17.5–6). No scraping, no undocumented/private endpoints, no access-control bypasses — ever.

## 1. Interface (async)

```python
class MarketDataProvider(Protocol):
    async def get_supported_instruments(self) -> list[Instrument]: ...
    async def get_historical_candles(self, instrument, timeframe, start, end) -> list[Candle]: ...
    async def subscribe_to_updates(self, instrument, timeframe) -> AsyncIterator[Candle]: ...  # or raise NotSupported
    async def health_check(self) -> ProviderHealth: ...  # {ok, latency_ms, last_ts, message}
```
Implement **only officially supported** methods; unsupported streaming ⇒ documented polling with rate limits + expected latency recorded in provider config.

## 2. Normalizer contract
Provider payload → canonical candle (`PLAN §7.5`): `{provider, instrument, market_category, timeframe, timestamp(open_time, UTC), open, high, low, close, volume|null, is_complete}`. Rules: convert tz→UTC and **align to timeframe grid** (reject/flag misaligned); preserve provider symbol mapping in `instruments.provider_symbol`; deduplicate on `(provider,instrument,timeframe,ts)`; detect out-of-order, gaps, duplicates, suspicious jumps (configurable `max_gap_pct`); page historical fetch respecting rate limits (token bucket per provider); exponential backoff + jitter on 429/5xx, circuit-breaker after N failures ⇒ health `disconnected`.

## 3. Feed health & staleness
Per (provider,instrument,timeframe): `last_success_ts`, `stale_after_s` (default: `2× timeframe + 30s`, configurable), heartbeat from worker. Stale ⇒ system `degraded`, validator `STALE_DATA`/`DATA_QUALITY_LOCKOUT`, **never** present as "no signal".

## 4. Adapter acceptance checklist (blocks live use)
☐ Official API docs + ToS/licence verified & linked here: ___ · ☐ Keys via env secrets only · ☐ Historical candle alignment proof (sample vs provider) · ☐ Rate-limit behaviour tested · ☐ Reconnect/resume tested (no dup candles) · ☐ Outage ⇒ health flips · ☐ `health_check` used by `POST /api/providers/{id}/test`

## 5. Adding a provider
New module under `services/api/providers/<id>.py` implementing §1 + normalizer mapping tests with recorded fixtures (real provider payloads, secrets stripped). No changes to strategy/signal code permitted — proving provider independence.
