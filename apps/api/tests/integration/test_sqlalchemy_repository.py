import asyncio
import os
from datetime import UTC, datetime
from decimal import Decimal

import pytest
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.domain.portfolio.models import BalanceSnapshot, BrokerAccount, Position
from app.domain.portfolio.sqlalchemy_repository import SQLAlchemyPortfolioRepository

pytestmark = pytest.mark.integration


def test_sqlalchemy_repository_round_trips_portfolio_data() -> None:
    if os.getenv("RUN_DB_TESTS") != "true":
        pytest.skip("Set RUN_DB_TESTS=true to run PostgreSQL integration tests")

    async def run_test() -> None:
        engine = create_async_engine(os.environ["DATABASE_URL"])
        session_factory = async_sessionmaker(engine, expire_on_commit=False)
        account_id = "DU-P1-T8"
        updated_at = datetime(2026, 6, 6, tzinfo=UTC)

        async with session_factory() as session:
            try:
                repository = SQLAlchemyPortfolioRepository(session)
                account = await repository.upsert_broker_account(
                    BrokerAccount(
                        broker="ibkr",
                        account_id=account_id,
                        display_name="Integration Account",
                        base_currency="USD",
                        auth_status="authenticated",
                        last_synced_at=updated_at,
                    )
                )
                await repository.add_balance_snapshot(
                    BalanceSnapshot(
                        broker_account_id=account.id,
                        net_liquidation=Decimal("2500.00"),
                        cash=Decimal("1000.00"),
                        buying_power=Decimal("5000.00"),
                        currency="USD",
                        snapshot_at=updated_at,
                        raw_payload={"netLiquidation": "2500.00"},
                    )
                )
                await repository.upsert_position(
                    Position(
                        broker_account_id=account.id,
                        symbol="AAPL",
                        asset_class="stock",
                        quantity=Decimal("10"),
                        market_value=Decimal("1800.50"),
                        average_cost=Decimal("170.00"),
                        cost_basis=Decimal("1700.00"),
                        unrealized_pnl=Decimal("100.50"),
                        currency="USD",
                        updated_at=updated_at,
                        raw_payload={"symbol": "AAPL"},
                    )
                )
                await repository.upsert_position(
                    Position(
                        broker_account_id=account.id,
                        symbol="AAPL",
                        asset_class="stock",
                        quantity=Decimal("15"),
                        market_value=Decimal("2700.75"),
                        average_cost=Decimal("170.00"),
                        cost_basis=Decimal("2550.00"),
                        unrealized_pnl=Decimal("150.75"),
                        currency="USD",
                        updated_at=updated_at,
                        raw_payload={"symbol": "AAPL", "updated": True},
                    )
                )

                accounts = await repository.list_broker_accounts("ibkr")
                latest_balance = await repository.get_latest_balance_snapshot(account.id)
                positions = await repository.list_positions(account.id)

                assert any(saved.account_id == account_id for saved in accounts)
                assert latest_balance is not None
                assert latest_balance.raw_payload == {"netLiquidation": "2500.00"}
                assert len(positions) == 1
                assert positions[0].quantity == Decimal("15.00000000")
                assert positions[0].raw_payload == {"symbol": "AAPL", "updated": True}
            finally:
                await session.execute(
                    delete(BrokerAccount).where(BrokerAccount.account_id == account_id)
                )
                await session.commit()
                await engine.dispose()

    asyncio.run(run_test())
