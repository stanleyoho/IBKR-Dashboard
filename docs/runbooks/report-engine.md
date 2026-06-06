# Report Engine Runbook

Date: 2026-06-06

## Purpose

This runbook verifies the Phase 4 report engine. The MVP report engine is deterministic and does not require an external LLM provider. It is designed as a stable, testable base for later AI-assisted language generation.

## Report Contract

Each report section separates:

- `facts`: values present in input data.
- `inferences`: conclusions derived from rules and exposures.
- `uncertainties`: missing data, delayed data, or unavailable context.
- `guardrails`: constraints that prevent over-trading or misuse.

Every report includes a disclaimer.

## API Check

Start the API:

```bash
cd apps/api
uv run uvicorn app.main:app --reload
```

Generate a daily report:

```bash
curl -X POST http://localhost:8000/api/reports/daily \
  -H 'Content-Type: application/json' \
  -d '{"portfolio_note":"Cash is intentionally high.","macro_notes":["CPI next week"],"watchlist":["QQQ","SOXX","SMH","SOXS"]}'
```

Expected response shape:

```json
{
  "report_type": "daily",
  "title": "Daily Market Brief",
  "sections": [
    {
      "section_id": "market_brief",
      "heading": "Market Brief",
      "facts": [],
      "inferences": [],
      "uncertainties": [],
      "guardrails": []
    }
  ],
  "generated_at": "2026-06-06T00:00:00Z",
  "disclaimer": "This report is decision support, not financial advice or an order instruction."
}
```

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

- This engine is report generation, not autonomous decision-making.
- It must not invent prices or positions.
- External LLM integration should be added behind a provider boundary later.
- The deterministic generator remains the fallback when LLM output is unavailable or unsafe.
