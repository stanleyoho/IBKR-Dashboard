# Risk Engine Runbook

Date: 2026-06-06

## Purpose

This runbook verifies the Phase 3 risk and rule engine. The engine converts portfolio exposure and market snapshots into rule evaluations and a market mode.

Phase 3 is read-only. It does not place orders and does not make autonomous investment decisions.

## Current Rules

| Rule ID | Purpose |
| --- | --- |
| `cash_buffer` | Checks cash ratio against Stanley's reserve rule |
| `leveraged_tech_exposure` | Checks QLD / leveraged technology exposure |
| `high_beta_satellite` | Checks high beta satellite exposure |
| `hedge_conflict` | Warns when SOXS or inverse hedge conflicts with long technology exposure |
| `qqq_support` | Checks QQQ latest close against the active support level |
| `semiconductor_pressure` | Checks SOXX and SMH against MA20 |
| `soxs_trade_window` | Allows SOXS only under defensive short-term conditions |

## API Check

Start the API:

```bash
cd apps/api
uv run uvicorn app.main:app --reload
```

Check the risk summary:

```bash
curl http://localhost:8000/api/risk/summary
```

Expected response shape:

```json
{
  "market_mode": "neutral",
  "total_equity": "40676.25",
  "cash": "31000",
  "cash_ratio": "0.76212",
  "exposures": [],
  "rules": [],
  "generated_at": "2026-06-06T00:00:00Z"
}
```

Exact values may differ as the service is later wired to live portfolio and market snapshots.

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

Frontend PoC gate:

```bash
npm ci
npm run typecheck
npm test
npm run build
```

## Notes

- `qqq_support=700` is an initial versioned parameter, not a permanent hard-coded belief.
- SOXS is treated as a short-term tactical hedge/trade window, not a long-term holding.
- Later phases should wire the service to real portfolio and market snapshot repositories instead of the MVP static service input.
