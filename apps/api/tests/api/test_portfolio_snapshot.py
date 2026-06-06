from datetime import UTC, datetime
from decimal import Decimal
from uuid import uuid4

from fastapi.testclient import TestClient

from app.domain.portfolio.dependencies import get_portfolio_snapshot_service
from app.domain.portfolio.schemas import (
    BalanceSnapshotRead,
    BrokerAccountRead,
    PortfolioSnapshotRead,
    PositionRead,
)
from app.main import create_app


class MockPortfolioSnapshotService:
    async def get_snapshot(self) -> PortfolioSnapshotRead:
        account_id = uuid4()
        now = datetime(2026, 6, 6, tzinfo=UTC)
        return PortfolioSnapshotRead(
            accounts=[
                BrokerAccountRead(
                    id=account_id,
                    broker="ibkr",
                    account_id="DU123456",
                    display_name="Demo",
                    base_currency="USD",
                    auth_status="authenticated",
                    last_synced_at=now,
                    created_at=now,
                    updated_at=now,
                )
            ],
            balances=[
                BalanceSnapshotRead(
                    id=uuid4(),
                    broker_account_id=account_id,
                    net_liquidation=Decimal("2500.00"),
                    cash=Decimal("1000.00"),
                    buying_power=Decimal("5000.00"),
                    currency="USD",
                    snapshot_at=now,
                    raw_payload={"netLiquidation": "2500.00"},
                    created_at=now,
                )
            ],
            positions=[
                PositionRead(
                    id=uuid4(),
                    broker_account_id=account_id,
                    symbol="AAPL",
                    asset_class="stock",
                    quantity=Decimal("10"),
                    market_value=Decimal("1800.50"),
                    average_cost=Decimal("170.00"),
                    cost_basis=Decimal("1700.00"),
                    unrealized_pnl=Decimal("100.50"),
                    currency="USD",
                    updated_at=now,
                    raw_payload={"symbol": "AAPL"},
                )
            ],
            last_synced_at=now,
        )


def test_portfolio_snapshot_route_returns_normalized_snapshot() -> None:
    app = create_app()
    app.dependency_overrides[get_portfolio_snapshot_service] = lambda: (
        MockPortfolioSnapshotService()
    )
    client = TestClient(app)

    response = client.get("/api/portfolio/snapshot")

    assert response.status_code == 200
    payload = response.json()
    assert payload["accounts"][0]["account_id"] == "DU123456"
    assert payload["balances"][0]["net_liquidation"] == "2500.00"
    assert payload["positions"][0]["symbol"] == "AAPL"
