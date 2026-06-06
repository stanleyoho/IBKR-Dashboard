from datetime import UTC, datetime
from decimal import Decimal

from app.brokers.ibkr.schemas import (
    IBKRAccountPayload,
    IBKRPositionPayload,
    parse_ibkr_payload,
)


def test_ibkr_payload_schemas_ignore_unknown_fields() -> None:
    account = parse_ibkr_payload(
        IBKRAccountPayload,
        {
            "accountId": "DU123456",
            "displayName": "IBKR Demo Account",
            "baseCurrency": "USD",
            "futureField": "ignored",
        },
    )

    assert account.account_id == "DU123456"
    assert "futureField" not in account.model_dump()


def test_ibkr_position_payload_accepts_gateway_aliases() -> None:
    updated_at = datetime(2026, 6, 6, tzinfo=UTC)

    position = IBKRPositionPayload.model_validate(
        {
            "accountId": "DU123456",
            "symbol": "QQQ",
            "assetClass": "stock",
            "quantity": Decimal("10"),
            "marketValue": Decimal("7000.00"),
            "averageCost": Decimal("650.00"),
            "costBasis": Decimal("6500.00"),
            "unrealizedPnl": Decimal("500.00"),
            "currency": "USD",
            "updatedAt": updated_at,
            "ignoredNested": {"anything": True},
        }
    )

    assert position.account_id == "DU123456"
    assert position.market_value == Decimal("7000.00")
    assert "ignoredNested" not in position.model_dump()
