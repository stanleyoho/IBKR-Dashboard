from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime
from uuid import UUID

from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.portfolio.models import BalanceSnapshot, BrokerAccount, Position, SyncJob


class SQLAlchemyPortfolioRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def upsert_broker_account(self, account: BrokerAccount) -> BrokerAccount:
        existing = await self._scalar(
            select(BrokerAccount).where(
                BrokerAccount.broker == account.broker,
                BrokerAccount.account_id == account.account_id,
            )
        )
        if existing is None:
            self._session.add(account)
            await self._session.flush()
            return account

        existing.display_name = account.display_name
        existing.base_currency = account.base_currency
        existing.auth_status = account.auth_status
        existing.last_synced_at = account.last_synced_at
        await self._session.flush()
        return existing

    async def list_broker_accounts(self, broker: str | None = None) -> Sequence[BrokerAccount]:
        statement = select(BrokerAccount)
        if broker is not None:
            statement = statement.where(BrokerAccount.broker == broker)

        result = await self._session.scalars(statement)
        return result.all()

    async def add_balance_snapshot(self, snapshot: BalanceSnapshot) -> BalanceSnapshot:
        self._session.add(snapshot)
        await self._session.flush()
        return snapshot

    async def get_latest_balance_snapshot(self, broker_account_id: UUID) -> BalanceSnapshot | None:
        return await self._scalar(
            select(BalanceSnapshot)
            .where(BalanceSnapshot.broker_account_id == broker_account_id)
            .order_by(BalanceSnapshot.snapshot_at.desc())
            .limit(1)
        )

    async def upsert_position(self, position: Position) -> Position:
        existing = await self._scalar(
            select(Position).where(
                Position.broker_account_id == position.broker_account_id,
                Position.symbol == position.symbol,
                Position.asset_class == position.asset_class,
            )
        )
        if existing is None:
            self._session.add(position)
            await self._session.flush()
            return position

        existing.quantity = position.quantity
        existing.market_value = position.market_value
        existing.average_cost = position.average_cost
        existing.cost_basis = position.cost_basis
        existing.unrealized_pnl = position.unrealized_pnl
        existing.currency = position.currency
        existing.updated_at = position.updated_at
        existing.raw_payload = position.raw_payload
        await self._session.flush()
        return existing

    async def list_positions(self, broker_account_id: UUID) -> Sequence[Position]:
        result = await self._session.scalars(
            select(Position).where(Position.broker_account_id == broker_account_id)
        )
        return result.all()

    async def create_sync_job(self, job: SyncJob) -> SyncJob:
        self._session.add(job)
        await self._session.flush()
        return job

    async def complete_sync_job(
        self,
        sync_job_id: UUID,
        *,
        status: str,
        finished_at: datetime,
        error_message: str | None = None,
    ) -> SyncJob:
        job = await self._session.get(SyncJob, sync_job_id)
        if job is None:
            raise ValueError(f"Sync job not found: {sync_job_id}")

        job.status = status
        job.finished_at = finished_at
        job.error_message = error_message
        await self._session.flush()
        return job

    async def commit(self) -> None:
        await self._session.commit()

    async def rollback(self) -> None:
        await self._session.rollback()

    async def _scalar[T](self, statement: Select[tuple[T]]) -> T | None:
        return await self._session.scalar(statement)
