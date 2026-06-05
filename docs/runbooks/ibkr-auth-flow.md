# IBKR Auth Flow Runbook

## Purpose

This runbook documents the exact local flow for running the portfolio PoC container, completing the required manual IBKR login, checking session status, and recovering from an expired session.

## Preconditions

- Docker Desktop or an equivalent Docker engine is installed on the host machine.
- IBKR Client Portal Gateway is installed on the same host machine as the Docker container.
- The operator has a working IBKR account with access to Client Portal Gateway login.
- Port `3000` is free for the UI, port `3001` is free for the API, and port `5000` is free for the local IBKR Gateway.

## Start The PoC Container

1. From the project root, start the PoC stack:

   ```bash
   docker compose up --build
   ```

2. Wait for both processes inside the container to boot:
   - the API listens on `http://localhost:3001`
   - the UI preview listens on `http://localhost:3000`

3. Keep this terminal open. The container writes the SQLite database to `./data/portfolio.db` on the host.

## Complete Manual IBKR Login

1. Launch IBKR Client Portal Gateway on the host machine.
2. Open `https://localhost:5000` in the host browser.
3. Log in with the normal IBKR username and password.
4. Complete the required two-factor authentication challenge.
5. Finish when the Gateway page shows a successful login message.

The container does not replace the Gateway login. IBKR requires the manual browser-based session on the host.

## Confirm Auth Status

1. In a second terminal on the host, query the Gateway auth status endpoint:

   ```bash
   curl -k https://localhost:5000/v1/api/iserver/auth/status
   ```

2. Treat the session as ready only when the JSON response shows:
   - `"connected": true`
   - `"authenticated": true`

3. If you also see `"competing": true`, stop and resolve the competing session before relying on the PoC.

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
