import asyncio
from collections.abc import Sequence
from datetime import UTC, datetime
from decimal import Decimal
from typing import ClassVar
from uuid import UUID, uuid4

from app.brokers.types import (
    BrokerAccountSnapshot,
    BrokerAuthStatus,
    BrokerBalanceSnapshot,
    BrokerId,
    BrokerPositionSnapshot,
    BrokerSyncCapabilities,
    RefreshPortfolioResult,
)
from app.domain.portfolio.models import BalanceSnapshot, BrokerAccount, Position, SyncJob
from app.domain.portfolio.sync_service import PortfolioSyncService


class FakePortfolioRepository:
    def __init__(self) -> None:
        self.accounts: dict[str, BrokerAccount] = {}
        self.balances: list[BalanceSnapshot] = []
        self.positions: dict[tuple[UUID, str, str], Position] = {}
        self.sync_jobs: dict[UUID, SyncJob] = {}
        self.commits = 0
        self.rollbacks = 0

    async def upsert_broker_account(self, account: BrokerAccount) -> BrokerAccount:
        existing = self.accounts.get(account.account_id)
        if existing is None:
            account.id = uuid4()
            account.created_at = self._default_datetime(account.created_at)
            account.updated_at = self._default_datetime(account.updated_at)
            self.accounts[account.account_id] = account
            return account

        existing.display_name = account.display_name
        existing.base_currency = account.base_currency
        existing.auth_status = account.auth_status
        existing.last_synced_at = account.last_synced_at
        return existing

    async def list_broker_accounts(self, broker: str | None = None) -> Sequence[BrokerAccount]:
        return list(self.accounts.values())

    async def add_balance_snapshot(self, snapshot: BalanceSnapshot) -> BalanceSnapshot:
        snapshot.id = uuid4()
        snapshot.created_at = self._default_datetime(snapshot.created_at)
        self.balances.append(snapshot)
        return snapshot

    async def get_latest_balance_snapshot(self, broker_account_id: UUID) -> BalanceSnapshot | None:
        snapshots = [
            snapshot
            for snapshot in self.balances
            if snapshot.broker_account_id == broker_account_id
        ]
        return snapshots[-1] if snapshots else None

    async def upsert_position(self, position: Position) -> Position:
        key = (position.broker_account_id, position.symbol, position.asset_class)
        existing = self.positions.get(key)
        if existing is None:
            position.id = uuid4()
            position.updated_at = self._default_datetime(position.updated_at)
            self.positions[key] = position
            return position

        existing.quantity = position.quantity
        existing.market_value = position.market_value
        existing.raw_payload = position.raw_payload
        return existing

    async def list_positions(self, broker_account_id: UUID) -> Sequence[Position]:
        return [
            position
            for position in self.positions.values()
            if position.broker_account_id == broker_account_id
        ]

    async def create_sync_job(self, job: SyncJob) -> SyncJob:
        if job.id is None:
            job.id = uuid4()
        self.sync_jobs[job.id] = job
        return job

    async def complete_sync_job(
        self,
        sync_job_id: UUID,
        *,
        status: str,
        finished_at: datetime,
        error_message: str | None = None,
    ) -> SyncJob:
        job = self.sync_jobs[sync_job_id]
        job.status = status
        job.finished_at = finished_at
        job.error_message = error_message
        return job

    async def commit(self) -> None:
        self.commits += 1

    async def rollback(self) -> None:
        self.rollbacks += 1

    def _default_datetime(self, value: datetime | None) -> datetime:
        return value or datetime(2026, 6, 6, tzinfo=UTC)


class FakeBrokerAdapter:
    broker_id: ClassVar[BrokerId] = "ibkr"

    def __init__(self, *, fail: bool = False, quantity: Decimal = Decimal("10")) -> None:
        self.fail = fail
        self.quantity = quantity
        self.updated_at = datetime(2026, 6, 6, tzinfo=UTC)

    async def refresh_portfolio(self) -> RefreshPortfolioResult:
        if self.fail:
            raise RuntimeError("Gateway failed")

        return RefreshPortfolioResult(
            accounts=[
                BrokerAccountSnapshot(
                    broker="ibkr",
                    account_id="DU123456",
                    display_name="Demo",
                    base_currency="USD",
                    auth_status="authenticated",
                    raw_payload={"accountId": "DU123456"},
                )
            ],
            balances=[
                BrokerBalanceSnapshot(
                    broker="ibkr",
                    account_id="DU123456",
                    net_liquidation=Decimal("2500.00"),
                    cash=Decimal("1000.00"),
                    buying_power=Decimal("5000.00"),
                    currency="USD",
                    updated_at=self.updated_at,
                    raw_payload={"netLiquidation": "2500.00"},
                )
            ],
            positions=[
                BrokerPositionSnapshot(
                    broker="ibkr",
                    account_id="DU123456",
                    symbol="AAPL",
                    asset_class="stock",
                    quantity=self.quantity,
                    market_value=Decimal("1800.50"),
                    average_cost=Decimal("170.00"),
                    cost_basis=Decimal("1700.00"),
                    unrealized_pnl=Decimal("100.50"),
                    currency="USD",
                    updated_at=self.updated_at,
                    raw_payload={"symbol": "AAPL"},
                )
            ],
        )

    async def get_auth_status(self) -> BrokerAuthStatus:
        return BrokerAuthStatus(
            broker="ibkr",
            status="authenticated",
            connected=True,
            authenticated=True,
            competing=False,
            checked_at=self.updated_at,
        )

    async def list_accounts(self) -> Sequence[BrokerAccountSnapshot]:
        return (await self.refresh_portfolio()).accounts

    async def get_balances(self, account_id: str) -> BrokerBalanceSnapshot:
        return (await self.refresh_portfolio()).balances[0]

    async def list_positions(self, account_id: str) -> Sequence[BrokerPositionSnapshot]:
        return (await self.refresh_portfolio()).positions

    def get_sync_capabilities(self) -> BrokerSyncCapabilities:
        return BrokerSyncCapabilities(
            supports_manual_refresh=True,
            supports_polling=False,
            supports_streaming=False,
        )


def test_portfolio_sync_service_persists_fixture_snapshot() -> None:
    async def run_sync() -> None:
        repository = FakePortfolioRepository()
        service = PortfolioSyncService(repository, FakeBrokerAdapter())

        response = await service.refresh_portfolio()

        assert response.status == "success"
        assert response.account_count == 1
        assert response.position_count == 1
        assert repository.commits == 1
        assert repository.accounts["DU123456"].auth_status == "authenticated"
        assert repository.balances[0].raw_payload == {"netLiquidation": "2500.00"}
        assert list(repository.positions.values())[0].raw_payload == {"symbol": "AAPL"}
        assert repository.sync_jobs[response.sync_job_id].status == "success"

    asyncio.run(run_sync())


def test_portfolio_sync_service_upserts_positions() -> None:
    async def run_sync() -> None:
        repository = FakePortfolioRepository()

        await PortfolioSyncService(
            repository, FakeBrokerAdapter(quantity=Decimal("10"))
        ).refresh_portfolio()
        await PortfolioSyncService(
            repository, FakeBrokerAdapter(quantity=Decimal("15"))
        ).refresh_portfolio()

        positions = list(repository.positions.values())
        assert len(positions) == 1
        assert positions[0].quantity == Decimal("15")

    asyncio.run(run_sync())


def test_portfolio_sync_service_records_failed_job() -> None:
    async def run_sync() -> None:
        repository = FakePortfolioRepository()
        service = PortfolioSyncService(repository, FakeBrokerAdapter(fail=True))

        try:
            await service.refresh_portfolio()
        except RuntimeError:
            pass
        else:
            raise AssertionError("Expected RuntimeError")

        assert repository.rollbacks == 1
        assert repository.commits == 1
        assert list(repository.sync_jobs.values())[0].status == "failed"

    asyncio.run(run_sync())
