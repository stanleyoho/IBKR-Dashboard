# Market Data Layer Runbook

Date: 2026-06-06

## Purpose

This runbook verifies the Phase 2 market data layer: watchlist tables, OHLCV bars, technical indicators, refresh jobs, and snapshot API.

The current provider is `fixture`. It is intentionally deterministic and does not require an external market data API key.

## Local API Flow

From the repository root:

```bash
docker compose up -d postgres
cd apps/api
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

Refresh fixture market data:

```bash
curl -X POST http://localhost:8000/api/market/refresh \
  -H 'Content-Type: application/json' \
  -d '{"symbols":["QQQ","SOXX","SMH","SOXS"],"lookback_days":90,"provider":"fixture"}'
```

Read watchlist symbols:

```bash
curl http://localhost:8000/api/market/watchlist
```

Read snapshots:

```bash
curl 'http://localhost:8000/api/market/snapshot?symbols=QQQ,SOXX,SMH,SOXS'
```

## Expected Behavior

- Refresh creates a `market_data_jobs` record.
- Refresh upserts `market_bars`.
- Refresh recomputes `technical_indicators`.
- Snapshot returns latest close, MA values, ATR, provider, bar date, and freshness when data exists.
- Snapshot returns `freshness: "missing_data"` for symbols without bars.

## Verification

Fast local gate:

```bash
cd apps/api
uv run ruff check .
uv run ruff format --check .
uv run pyright
uv run pytest --cov=app --cov-report=term-missing --cov-fail-under=80
uv run alembic heads
```

PostgreSQL integration gate:

```bash
docker compose up -d postgres
cd apps/api
uv run alembic upgrade head
RUN_DB_TESTS=true uv run pytest tests/integration
```

## Provider Notes

- `fixture` is the only provider wired into runtime dependencies in Phase 2.
- Polygon / Massive and IBKR market data should be added behind `MarketDataProvider`, not directly inside routes or services.
- Do not store API keys in the repo. Add provider keys through environment variables when a production provider is introduced.

## Non-Goals

- No tick-level feed.
- No order book.
- No options Greeks.
- No automated trading.
