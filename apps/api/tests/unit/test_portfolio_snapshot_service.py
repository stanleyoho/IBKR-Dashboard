import asyncio
from datetime import UTC, datetime
from decimal import Decimal

from app.domain.portfolio.models import BalanceSnapshot
from app.domain.portfolio.snapshot_service import PortfolioSnapshotService
from app.domain.portfolio.sync_service import PortfolioSyncService
from tests.unit.test_portfolio_sync_service import FakeBrokerAdapter, FakePortfolioRepository


def test_portfolio_snapshot_service_returns_empty_state() -> None:
    async def run_snapshot() -> None:
        repository = FakePortfolioRepository()
        snapshot = await PortfolioSnapshotService(repository).get_snapshot()

        assert snapshot.accounts == []
        assert snapshot.balances == []
        assert snapshot.positions == []
        assert snapshot.last_synced_at is None

    asyncio.run(run_snapshot())


def test_portfolio_snapshot_service_returns_latest_balances_and_positions() -> None:
    async def run_snapshot() -> None:
        repository = FakePortfolioRepository()
        await PortfolioSyncService(repository, FakeBrokerAdapter()).refresh_portfolio()

        account = repository.accounts["DU123456"]
        await repository.add_balance_snapshot(
            BalanceSnapshot(
                broker_account_id=account.id,
                net_liquidation=Decimal("2600.00"),
                cash=Decimal("1100.00"),
                buying_power=Decimal("5200.00"),
                currency="USD",
                snapshot_at=datetime(2026, 6, 7, tzinfo=UTC),
                raw_payload={"netLiquidation": "2600.00"},
            )
        )

        snapshot = await PortfolioSnapshotService(repository).get_snapshot()

        assert snapshot.accounts[0].account_id == "DU123456"
        assert snapshot.balances[0].net_liquidation == Decimal("2600.00")
        assert snapshot.positions[0].symbol == "AAPL"
        assert snapshot.last_synced_at is not None

    asyncio.run(run_snapshot())
