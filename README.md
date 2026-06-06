# IBKR Dashboard

Single-user, read-only portfolio sync workspace for Interactive Brokers first, with room for future broker adapters.

這個 repo 是以 Interactive Brokers 為第一個 connector 的個人投資組合同步工作區，目前維持「唯讀、不下單」原則。

## Current Shape

This repository now has two tracks:

- `src/`: original TypeScript/Fastify/Vite/SQLite PoC, preserved as product reference and UI slice.
- `apps/api/`: FastAPI/PostgreSQL mainline for IBKR read-only sync and market data.

目前 repo 有兩條線：

- `src/`：原本 TypeScript/Fastify/Vite/SQLite PoC，保留作為產品與 UI 參考。
- `apps/api/`：FastAPI/PostgreSQL 主線，負責 IBKR read-only sync 與 market data layer。

## Implemented

- FastAPI API scaffold with `/health`
- PostgreSQL schema with Alembic migration
- Broker-agnostic account, balance, position, option contract, and sync job models
- IBKR Client Portal Gateway auth status contract and route
- IBKR accounts / ledger / positions refresh flow
- `POST /api/portfolio/refresh`
- `GET /api/portfolio/snapshot`
- Market data watchlist, OHLCV bars, indicators, refresh jobs, and snapshot API
- `POST /api/market/refresh`
- `GET /api/market/watchlist`
- `GET /api/market/snapshot`
- Risk and rule engine for cash buffer, exposure, hedge conflict, QQQ support, semiconductor pressure, and market mode
- `GET /api/risk/summary`
- Deterministic daily report engine with facts, inferences, uncertainties, guardrails, and disclaimer
- `POST /api/reports/daily`
- GitHub Actions CI for frontend PoC and FastAPI API
- PostgreSQL-backed repository integration test in CI
- API Docker build in CI

## Not Implemented

- Order placement
- Automated trading
- Fubon adapter
- Frontend migration from the TypeScript PoC to `apps/api`
- Production market data provider API key integration
- Tick-level feed, order book, or options Greeks
- AI autonomous investment decisions
- External LLM report generation as a required runtime dependency
- Complex backtesting
- Production deployment

## Prerequisites

- Node.js 22+
- npm
- Python 3.12+
- `uv`
- Docker Desktop or equivalent Docker engine for PostgreSQL and compose workflows
- IBKR Client Portal Gateway for live local Gateway testing

## Frontend PoC

Install dependencies:

```bash
npm ci
```

Run checks:

```bash
npm run typecheck
npm test
npm run build
```

Run the PoC dev workflow:

```bash
npm run dev
```

`npm test` runs Vitest unit/integration tests. Playwright e2e remains available separately:

```bash
npm run test:e2e
```

## FastAPI Mainline

From `apps/api`:

```bash
uv sync --dev
uv run ruff check .
uv run ruff format --check .
uv run pyright
uv run pytest --cov=app --cov-report=term-missing --cov-fail-under=80
uv run alembic heads
```

Run PostgreSQL and migrations when Docker is available:

```bash
docker compose up -d postgres
cd apps/api
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

The API listens on `http://localhost:8000`.

## Environment

See [apps/api/.env.example](apps/api/.env.example).

Important API variables:

- `DATABASE_URL`
- `IBKR_GATEWAY_URL`
- `RUN_DB_TESTS`
- `APP_NAME`
- `APP_VERSION`

## API Routes

```bash
GET /health
GET /api/brokers/ibkr/auth-status
POST /api/portfolio/refresh
GET /api/portfolio/snapshot
POST /api/market/refresh
GET /api/market/watchlist
GET /api/market/snapshot?symbols=QQQ,SOXX,SMH,SOXS
GET /api/risk/summary
POST /api/reports/daily
```

`POST /api/portfolio/refresh` requires a local authenticated IBKR Client Portal Gateway session.
`POST /api/market/refresh` currently uses the fixture provider by default, so CI and local dev do not require a market data API key.

## CI

GitHub Actions workflow:

- `frontend-poc`: `npm ci`, typecheck, Vitest, build
- `api`: `uv sync --locked --dev`, Ruff, format check, Pyright, Alembic migration, pytest coverage, PostgreSQL integration test, Alembic head, Docker build

## Local Limitations

This machine currently does not have the `docker` CLI installed, so local Docker compose and Docker build smoke tests were not executed here. They are covered by GitHub Actions.

`npm audit` currently reports existing dependency vulnerabilities. I did not run `npm audit fix --force` because it can introduce breaking dependency changes.

## Docs

- [FastAPI API Runbook](apps/api/README.md)
- [IBKR Auth Flow Runbook](docs/runbooks/ibkr-auth-flow.md)
- [Market Data Layer Runbook](docs/runbooks/market-data-layer.md)
- [Risk Engine Runbook](docs/runbooks/risk-engine.md)
- [Report Engine Runbook](docs/runbooks/report-engine.md)
- [Portfolio PoC Overview](docs/product/portfolio-poc-overview.md)
- [Phase 1 Extraction Map](docs/architecture/phase-1-extraction-map.md)
