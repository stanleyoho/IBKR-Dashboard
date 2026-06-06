from datetime import UTC, date, datetime
from decimal import Decimal
from uuid import uuid4

from app.domain.portfolio.schemas import (
    BalanceSnapshotRead,
    BrokerAccountRead,
    OptionContractRead,
    PortfolioRefreshRequest,
    PortfolioRefreshResponse,
    PortfolioSnapshotRead,
    PositionRead,
    SyncJobRead,
)


def test_portfolio_request_and_snapshot_schemas_round_trip() -> None:
    account_id = uuid4()
    snapshot_id = uuid4()
    position_id = uuid4()
    sync_job_id = uuid4()
    now = datetime(2026, 6, 6, tzinfo=UTC)

    refresh_request = PortfolioRefreshRequest()
    refresh_response = PortfolioRefreshResponse(
        sync_job_id=sync_job_id,
        status="success",
        account_count=1,
        position_count=2,
        finished_at=now,
    )
    snapshot = PortfolioSnapshotRead(
        accounts=[
            BrokerAccountRead(
                id=account_id,
                broker="ibkr",
                account_id="U1234567",
                display_name="Main",
                base_currency="USD",
                auth_status="authenticated",
                last_synced_at=now,
                created_at=now,
                updated_at=now,
            )
        ],
        balances=[
            BalanceSnapshotRead(
                id=snapshot_id,
                broker_account_id=account_id,
                net_liquidation=Decimal("100000.00"),
                cash=Decimal("20000.00"),
                buying_power=Decimal("80000.00"),
                currency="USD",
                snapshot_at=now,
                raw_payload={"netLiquidation": 100000.0},
                created_at=now,
            )
        ],
        positions=[
            PositionRead(
                id=position_id,
                broker_account_id=account_id,
                symbol="QQQ",
                asset_class="stock",
                quantity=Decimal("10.0"),
                market_value=Decimal("5000.00"),
                average_cost=Decimal("450.00"),
                cost_basis=Decimal("4500.00"),
                unrealized_pnl=Decimal("500.00"),
                currency="USD",
                updated_at=now,
                raw_payload={"symbol": "QQQ"},
            )
        ],
        last_synced_at=now,
    )
    option_contract = OptionContractRead(
        id=uuid4(),
        position_id=position_id,
        underlying_symbol="QQQ",
        expiration_date=date(2027, 1, 15),
        strike=Decimal("30.0"),
        right="call",
        multiplier=100,
    )
    sync_job = SyncJobRead(
        id=sync_job_id,
        broker="ibkr",
        trigger_source="manual",
        status="success",
        started_at=now,
        finished_at=now,
        error_message=None,
        metadata={"account_count": 1},
    )

    assert refresh_request.broker == "ibkr"
    assert refresh_response.status == "success"
    assert snapshot.accounts[0].account_id == "U1234567"
    assert option_contract.right == "call"
    assert sync_job.metadata["account_count"] == 1
