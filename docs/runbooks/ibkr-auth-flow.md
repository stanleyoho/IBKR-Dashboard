# IBKR Auth Flow Runbook

## Purpose

This runbook documents the exact local flow for running IBKR Client Portal Gateway, completing the required manual IBKR login, checking session status, testing the FastAPI read-only routes, and recovering from an expired session.

## Preconditions

- Docker Desktop or an equivalent Docker engine is installed on the host machine when using PostgreSQL through compose.
- IBKR Client Portal Gateway is installed on the same host machine as the API.
- The operator has a working IBKR account with access to Client Portal Gateway login.
- Port `8000` is free for the FastAPI API, port `5432` is free for PostgreSQL, and port `5000` is free for the local IBKR Gateway.

## Start The FastAPI API

1. From the project root, start PostgreSQL when Docker is available:

   ```bash
   docker compose up -d postgres
   ```

2. Start the API from `apps/api`:

   ```bash
   cd apps/api
   uv sync --dev
   uv run alembic upgrade head
   uv run uvicorn app.main:app --reload
   ```

3. Confirm the API is alive:

   ```bash
   curl http://localhost:8000/health
   ```

## Complete Manual IBKR Login

1. Launch IBKR Client Portal Gateway on the host machine.
2. Open `https://localhost:5000` in the host browser.
3. Log in with the normal IBKR username and password.
4. Complete the required two-factor authentication challenge.
5. Finish when the Gateway page shows a successful login message.

The container does not replace the Gateway login. IBKR requires the manual browser-based session on the host.

## Confirm Gateway Auth Status

1. In a second terminal on the host, query the Gateway auth status endpoint:

   ```bash
   curl -k https://localhost:5000/v1/api/iserver/auth/status
   ```

2. Treat the session as ready only when the JSON response shows:
   - `"connected": true`
   - `"authenticated": true`

3. If you also see `"competing": true`, stop and resolve the competing session before relying on the PoC.

## Confirm FastAPI Auth Status

After Gateway auth succeeds, query the API route:

```bash
curl http://localhost:8000/api/brokers/ibkr/auth-status
```

Expected healthy response:

```json
{
  "broker": "ibkr",
  "status": "authenticated",
  "connected": true,
  "authenticated": true,
  "competing": false,
  "checked_at": "2026-06-06T00:00:00+00:00",
  "message": null
}
```

If `status` is `reauth_required`, follow the re-auth flow below.
If `status` is `disconnected`, restart the IBKR Gateway and log in again.

## Smoke Test Portfolio Refresh

Run a manual read-only refresh:

```bash
curl -X POST http://localhost:8000/api/portfolio/refresh \
  -H 'Content-Type: application/json' \
  -d '{"broker":"ibkr"}'
```

Then read the normalized snapshot:

```bash
curl http://localhost:8000/api/portfolio/snapshot
```

The refresh route writes normalized accounts, latest balances, positions, sync job status, and raw IBKR payloads into PostgreSQL. It does not place orders.

## Re-Auth Flow

Use this flow when refresh attempts fail, when the auth status command returns `"authenticated": false`, or when the Gateway session has timed out.

1. Re-check the current session state:

   ```bash
   curl -k https://localhost:5000/v1/api/iserver/auth/status
   ```

2. If the response shows `"connected": true` and `"authenticated": false`, initialize a fresh brokerage session:

   ```bash
   curl -k -X POST https://localhost:5000/v1/api/iserver/auth/ssodh/init \
     -H 'Content-Type: application/json' \
     -d '{"publish":true,"compete":true}'
   ```

3. Query the status endpoint again:

   ```bash
   curl -k https://localhost:5000/v1/api/iserver/auth/status
   ```

4. If `"authenticated": true` does not return, go back to `https://localhost:5000`, complete the login flow again, and re-run the status check.
5. If the response shows `"connected": false`, restart the IBKR Gateway first, then repeat the login and status check steps.

## Operational Notes

- IBKR documents `iserver/auth/status` as the session check endpoint for Client Portal Gateway sessions.
- IBKR documents `iserver/auth/ssodh/init` as the supported way to initialize a new brokerage session after the Gateway login is already in place.
- IBKR sessions can expire after inactivity, so operators should expect to repeat the re-auth flow during local testing.
- `IBKR_GATEWAY_URL` defaults to `https://localhost:5000/v1/api`.
- The FastAPI service uses `verify=False` for local Gateway HTTP calls because the Gateway commonly uses a local self-signed certificate.
- Keep the API read-only. No route in Phase 1 places orders.
