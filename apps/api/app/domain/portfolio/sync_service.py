from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from app.brokers.types import BrokerAdapter, RefreshPortfolioResult
from app.domain.portfolio.models import BalanceSnapshot, BrokerAccount, Position, SyncJob
from app.domain.portfolio.repositories import PortfolioRepository
from app.domain.portfolio.schemas import PortfolioRefreshResponse


class PortfolioSyncService:
    def __init__(self, repository: PortfolioRepository, adapter: BrokerAdapter) -> None:
        self._repository = repository
        self._adapter = adapter

    async def refresh_portfolio(self, trigger_source: str = "manual") -> PortfolioRefreshResponse:
        now = datetime.now(UTC)
        job = await self._repository.create_sync_job(
            SyncJob(
                broker=self._adapter.broker_id,
                trigger_source=trigger_source,
                status="running",
                started_at=now,
                job_metadata={},
            )
        )

        try:
            snapshot = await self._adapter.refresh_portfolio()
            account_ids = await self._persist_snapshot(snapshot, synced_at=now)
            finished_at = datetime.now(UTC)
            job.job_metadata = {
                "account_count": len(account_ids),
                "position_count": len(snapshot.positions),
            }
            await self._repository.complete_sync_job(
                job.id,
                status="success",
                finished_at=finished_at,
            )
            await self._repository.commit()

            return PortfolioRefreshResponse(
                sync_job_id=job.id,
                status="success",
                account_count=len(account_ids),
                position_count=len(snapshot.positions),
                finished_at=finished_at,
            )
        except Exception as error:
            await self._repository.rollback()
            failed_at = datetime.now(UTC)
            await self._repository.create_sync_job(
                SyncJob(
                    id=job.id,
                    broker=self._adapter.broker_id,
                    trigger_source=trigger_source,
                    status="failed",
                    started_at=now,
                    finished_at=failed_at,
                    error_message=str(error),
                    job_metadata={},
                )
            )
            await self._repository.commit()
            raise

    async def _persist_snapshot(
        self, snapshot: RefreshPortfolioResult, *, synced_at: datetime
    ) -> dict[str, UUID]:
        accounts_by_external_id: dict[str, UUID] = {}

        for account in snapshot.accounts:
            saved_account = await self._repository.upsert_broker_account(
                BrokerAccount(
                    broker=account.broker,
                    account_id=account.account_id,
                    display_name=account.display_name,
                    base_currency=account.base_currency,
                    auth_status=account.auth_status,
                    last_synced_at=synced_at,
                )
            )
            accounts_by_external_id[account.account_id] = saved_account.id

        for balance in snapshot.balances:
            broker_account_id = accounts_by_external_id[balance.account_id]
            await self._repository.add_balance_snapshot(
                BalanceSnapshot(
                    broker_account_id=broker_account_id,
                    net_liquidation=balance.net_liquidation,
                    cash=balance.cash,
                    buying_power=balance.buying_power,
                    currency=balance.currency,
                    snapshot_at=balance.updated_at,
                    raw_payload=balance.raw_payload,
                )
            )

        for position in snapshot.positions:
            broker_account_id = accounts_by_external_id[position.account_id]
            await self._repository.upsert_position(
                Position(
                    broker_account_id=broker_account_id,
                    symbol=position.symbol,
                    asset_class=position.asset_class,
                    quantity=position.quantity,
                    market_value=position.market_value,
                    average_cost=position.average_cost,
                    cost_basis=position.cost_basis,
                    unrealized_pnl=position.unrealized_pnl,
                    currency=position.currency,
                    updated_at=position.updated_at,
                    raw_payload=position.raw_payload,
                )
            )

        return accounts_by_external_id
