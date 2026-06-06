from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime
from typing import Protocol, runtime_checkable
from uuid import UUID

from app.domain.portfolio.models import BalanceSnapshot, BrokerAccount, Position, SyncJob


@runtime_checkable
class PortfolioRepository(Protocol):
    async def upsert_broker_account(self, account: BrokerAccount) -> BrokerAccount: ...

    async def list_broker_accounts(self, broker: str | None = None) -> Sequence[BrokerAccount]: ...

    async def add_balance_snapshot(self, snapshot: BalanceSnapshot) -> BalanceSnapshot: ...

    async def get_latest_balance_snapshot(
        self, broker_account_id: UUID
    ) -> BalanceSnapshot | None: ...

    async def upsert_position(self, position: Position) -> Position: ...

    async def list_positions(self, broker_account_id: UUID) -> Sequence[Position]: ...

    async def create_sync_job(self, job: SyncJob) -> SyncJob: ...

    async def complete_sync_job(
        self,
        sync_job_id: UUID,
        *,
        status: str,
        finished_at: datetime,
        error_message: str | None = None,
    ) -> SyncJob: ...

    async def commit(self) -> None: ...

    async def rollback(self) -> None: ...
