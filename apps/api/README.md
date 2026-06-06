# IBKR Dashboard API

FastAPI mainline for the read-only IBKR portfolio sync service and market data layer.

## Scope

- `GET /health`
- `GET /api/brokers/ibkr/auth-status`
- `POST /api/portfolio/refresh`
- `GET /api/portfolio/snapshot`
- `POST /api/market/refresh`
- `GET /api/market/watchlist`
- `GET /api/market/snapshot`
- `GET /api/risk/summary`
- `POST /api/reports/daily`
- PostgreSQL schema managed by Alembic
- Read-only IBKR Client Portal Gateway integration
- Fixture market data provider for CI and local dev
- Risk and rule engine for market mode and exposure checks
- Deterministic report engine with facts, inferences, uncertainties, and guardrails
- No order placement

## Environment

Copy `.env.example` values into your shell or local environment manager.

| Variable | Default | Purpose |
| --- | --- | --- |
| `APP_NAME` | `IBKR Dashboard API` | FastAPI app title |
| `APP_VERSION` | `0.1.0` | Health response version |
| `DATABASE_URL` | `postgresql+asyncpg://ibkr:ibkr@localhost:5432/ibkr_dashboard` | PostgreSQL connection |
| `IBKR_GATEWAY_URL` | `https://localhost:5000/v1/api` | Local IBKR Client Portal Gateway base URL |
| `RUN_DB_TESTS` | `false` | Set to `true` to run PostgreSQL integration tests |

## Local Setup

```bash
uv sync --dev
```

Start PostgreSQL with Docker when available:

```bash
docker compose up -d postgres
```

Run migrations:

```bash
uv run alembic upgrade head
```

Start the API:

```bash
uv run uvicorn app.main:app --reload
```

The API listens on `http://localhost:8000`.

## IBKR Gateway

1. Start IBKR Client Portal Gateway on the host.
2. Open `https://localhost:5000` and complete manual login and 2FA.
3. Confirm Gateway auth directly:

   ```bash
   curl -k https://localhost:5000/v1/api/iserver/auth/status
   ```

4. Confirm through this API:

   ```bash
   curl http://localhost:8000/api/brokers/ibkr/auth-status
   ```

## API Checks

```bash
curl http://localhost:8000/health
curl http://localhost:8000/api/brokers/ibkr/auth-status
curl -X POST http://localhost:8000/api/portfolio/refresh \
  -H 'Content-Type: application/json' \
  -d '{"broker":"ibkr"}'
curl http://localhost:8000/api/portfolio/snapshot
```

`/api/portfolio/refresh` requires an authenticated local IBKR Gateway session.

## Market Data Checks

The market data layer currently defaults to the `fixture` provider. This keeps local dev and CI deterministic while the provider boundary is stabilized.

```bash
curl -X POST http://localhost:8000/api/market/refresh \
  -H 'Content-Type: application/json' \
  -d '{"symbols":["QQQ","SOXX","SMH","SOXS"],"lookback_days":90,"provider":"fixture"}'
curl http://localhost:8000/api/market/watchlist
curl 'http://localhost:8000/api/market/snapshot?symbols=QQQ,SOXX,SMH,SOXS'
```

Snapshot responses include `freshness`. Symbols without stored bars return `missing_data` instead of raising a server error.

## Risk Engine Check

The risk engine turns portfolio and market context into exposure breakdowns, rule evaluations, and market mode.

```bash
curl http://localhost:8000/api/risk/summary
```

Current MVP rules cover cash buffer, leveraged technology exposure, high beta satellite exposure, SOXS hedge conflict, QQQ support, semiconductor MA20 pressure, and the short-term-only SOXS trade window.

## Report Engine Check

The report engine generates a deterministic daily report from request notes and risk summary inputs. It does not require an external LLM provider in the MVP.

```bash
curl -X POST http://localhost:8000/api/reports/daily \
  -H 'Content-Type: application/json' \
  -d '{"portfolio_note":"Cash is intentionally high.","macro_notes":["CPI next week"],"watchlist":["QQQ","SOXX","SMH","SOXS"]}'
```

Report sections separate `facts`, `inferences`, `uncertainties`, and `guardrails`, and every response includes a disclaimer.

## Verification

Fast local gate:

```bash
uv run ruff check .
uv run ruff format --check .
uv run pyright
uv run pytest
uv run pytest --cov=app --cov-report=term-missing --cov-fail-under=80
uv run alembic heads
```

PostgreSQL integration gate:

```bash
docker compose up -d postgres
uv run alembic upgrade head
RUN_DB_TESTS=true uv run pytest tests/integration
```

CI runs the integration test against a PostgreSQL service container.

## Docker

Build the API image:

```bash
docker build -t ibkr-dashboard-api .
```

From the repo root, run the API and PostgreSQL services:

```bash
docker compose up --build api postgres
```

The local machine used for this implementation does not currently have the `docker` CLI installed, so Docker build and compose smoke tests are covered by GitHub Actions rather than local verification.
