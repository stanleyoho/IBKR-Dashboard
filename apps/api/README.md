# IBKR Dashboard API

FastAPI mainline for the Phase 1 read-only IBKR portfolio sync service.

## Scope

- `GET /health`
- `GET /api/brokers/ibkr/auth-status`
- `POST /api/portfolio/refresh`
- `GET /api/portfolio/snapshot`
- PostgreSQL schema managed by Alembic
- Read-only IBKR Client Portal Gateway integration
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
