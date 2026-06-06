from datetime import datetime
from uuid import UUID

from app.domain.portfolio.models import BalanceSnapshot, BrokerAccount, Position, SyncJob
from app.domain.portfolio.repositories import PortfolioRepository


class DummyPortfolioRepository:
    async def upsert_broker_account(self, account: BrokerAccount) -> BrokerAccount:
        return account

    async def list_broker_accounts(self, broker: str | None = None) -> list[BrokerAccount]:
        return []

    async def add_balance_snapshot(self, snapshot: BalanceSnapshot) -> BalanceSnapshot:
        return snapshot

    async def get_latest_balance_snapshot(self, broker_account_id: UUID) -> BalanceSnapshot | None:
        return None

    async def upsert_position(self, position: Position) -> Position:
        return position

    async def list_positions(self, broker_account_id: UUID) -> list[Position]:
        return []

    async def create_sync_job(self, job: SyncJob) -> SyncJob:
        return job

    async def complete_sync_job(
        self,
        sync_job_id: UUID,
        *,
        status: str,
        finished_at: datetime,
        error_message: str | None = None,
    ) -> SyncJob:
        return SyncJob(
            id=sync_job_id,
            broker="ibkr",
            trigger_source="manual",
            status=status,
            started_at=finished_at,
            finished_at=finished_at,
            error_message=error_message,
            job_metadata={},
        )

    async def commit(self) -> None:
        return None

    async def rollback(self) -> None:
        return None


def test_portfolio_repository_protocol_accepts_expected_shape() -> None:
    repository = DummyPortfolioRepository()

    assert isinstance(repository, PortfolioRepository)
