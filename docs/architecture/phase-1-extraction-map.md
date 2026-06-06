# Phase 1 Extraction Map

Date: 2026-06-06

## Decision

Phase 1 evolves this repository directly. The existing TypeScript PoC remains as a reference and working slice while the new API-first mainline is added under `apps/api` with FastAPI, PostgreSQL, SQLAlchemy/Alembic, pytest coverage gates, and GitHub Actions.

The migration strategy is extraction, not a blind rewrite.

## Source Repo Roles

| Area | Existing Source | Phase 1 Use |
| --- | --- | --- |
| Product intent | `README.md`, `docs/product/portfolio-poc-overview.md` | Preserve read-only local-first broker-agnostic scope |
| IBKR auth operations | `docs/runbooks/ibkr-auth-flow.md` | Preserve as operational source for Gateway login and reauth |
| Domain model | `src/shared/domain/models.ts` | Translate to Pydantic schemas and SQLAlchemy models |
| Broker boundary | `src/server/brokers/types.ts` | Translate to Python protocol/interface |
| IBKR adapter shape | `src/server/brokers/ibkr/IBKRAdapter.ts` | Preserve adapter method shape; replace demo client with real Gateway client |
| IBKR client | `src/server/brokers/ibkr/ibkrClient.ts` | Do not reuse implementation; use only as contract placeholder |
| Sync orchestration | `src/server/services/portfolioSyncService.ts` | Translate refresh success/error flow and sync job semantics |
| Persistence | `src/server/db/*` | Use as conceptual reference; replace SQLite schema with normalized PostgreSQL |
| API route | `src/server/app.ts` | Preserve `/refresh` product behavior; redesign routes for FastAPI |
| Client state | `src/client/hooks/usePortfolio.ts` | Preserve snapshot shape and refresh UX expectations |
| Tests | `tests/**` | Recreate equivalent pytest/API/adapter/e2e coverage |

## Extract To Python

### Domain Schemas

Existing TypeScript concepts:

- `BrokerId`
- `AuthSessionStatus`
- `BrokerAccount`
- `BalanceSnapshot`
- `Position`
- `SyncJob`

Phase 1 Python targets:

- `Broker`
- `AuthStatus`
- `BrokerAccountRead`
- `BalanceSnapshotRead`
- `PositionRead`
- `SyncJobRead`
- SQLAlchemy models for accounts, balances, positions, option contracts, and sync jobs.

Required additions:

- `asset_class`
- `average_cost`
- `cost_basis`
- `unrealized_pnl`
- `raw_payload`
- option metadata for expiration, strike, right, multiplier.

### Broker Adapter Boundary

Existing contract:

- `getAuthStatus`
- `listPositions`
- `getBalances`
- `refreshPortfolio`
- `getSyncCapabilities`

Phase 1 Python target:

- `get_auth_status()`
- `list_accounts()`
- `get_ledger(account_id)`
- `list_positions(account_id)`
- `refresh_portfolio()`

Reason for change:

- The TypeScript PoC collapsed account, balances, and positions into a demo snapshot.
- The real IBKR Gateway flow requires auth status, accounts, ledger, and positions as separate calls.

### Sync Orchestration

Existing behavior to preserve:

- Create sync job at start.
- Persist account.
- Persist latest balance.
- Replace or upsert positions.
- Mark sync success.
- On adapter failure, mark sync error and rethrow.

Phase 1 additions:

- Store raw IBKR payloads in JSONB for audit/debugging.
- Use PostgreSQL transaction around refresh writes.
- Return a `sync_job_id` and counts from refresh API.

## Keep As Reference Only

Do not directly carry these into the FastAPI mainline:

- Fastify app implementation.
- SQLite schema as final schema.
- `better-sqlite3` repositories.
- Demo `createIBKRClient()` snapshot data.
- Existing server bootstrap behavior.

## Preserve Temporarily

Keep these while the new mainline is built:

- Current TypeScript PoC.
- Current Vite dashboard.
- Current tests.
- Current Docker workflow.

Removal or archival should happen only after the FastAPI/PostgreSQL Phase 1 exit gate passes.

## Phase 1 Ticket Mapping

| Ticket | Extraction Inputs | Output |
| --- | --- | --- |
| P1-T1 FastAPI scaffold | README runtime shape, existing local-first assumptions | `apps/api` with `/health`, Dockerfile, pytest baseline |
| P1-T2 PostgreSQL/Alembic | SQLite schema concepts | normalized PostgreSQL schema and initial migration |
| P1-T3 Domain/DB models | `src/shared/domain/models.ts`, repositories | SQLAlchemy models, Pydantic schemas, repositories |
| P1-T4 IBKR client contract | `src/server/brokers/types.ts`, `IBKRAdapter.ts`, runbook | Python broker protocols and IBKR client interface |
| P1-T5 Auth status | `docs/runbooks/ibkr-auth-flow.md` | `GET /api/brokers/ibkr/auth-status` |
| P1-T6 Refresh sync | `portfolioSyncService.ts`, repository semantics | real refresh service with transaction and sync job |
| P1-T7 Snapshot API | `usePortfolio.ts`, UI snapshot expectations | `GET /api/portfolio/snapshot` |
| P1-T8 CI gate | `package.json` verification spirit, quality gate doc | GitHub Actions for lint/type/test/coverage/migration/build |
| P1-T9 Docs/runbook | README, product overview, auth runbook | updated FastAPI/PostgreSQL local dev and auth docs |

## Initial Acceptance Criteria

- Existing PoC still builds/tests until intentionally retired.
- New `apps/api` can be developed independently.
- No live IBKR Gateway dependency in CI.
- CI uses fixtures/mocks for IBKR payloads.
- PostgreSQL schema keeps broker-agnostic fields from day one.
- Phase 1 does not add order placement.

## Open Questions

- Whether to keep the old TypeScript API route active after FastAPI `/api/portfolio/*` exists.
- Whether frontend should call FastAPI immediately in Phase 1 or wait until snapshot API is stable.
- Whether option symbols should be normalized from IBKR contract metadata or symbol parsing in Phase 1.

## Change Log

| Date | Change | Reason |
| --- | --- | --- |
| 2026-06-06 | Created extraction map | Start Phase 1 directly in `IBKR-Dashboard` while preserving PoC value |
| 2026-06-06 | Added FastAPI scaffold reference | P1-T1 created `apps/api` with health endpoint and baseline quality gates |
| 2026-06-06 | Added Phase 1 API mainline status | P1-T2 through P1-T9 added PostgreSQL/Alembic, domain models, IBKR contracts, auth, refresh, snapshot, CI, and docs |
