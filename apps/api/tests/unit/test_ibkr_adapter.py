import asyncio
from collections.abc import Sequence
from datetime import UTC, datetime
from decimal import Decimal

from app.brokers.ibkr.adapter import IBKRAdapter, create_ibkr_adapter, map_auth_status
from app.brokers.ibkr.client import IBKRClient
from app.brokers.ibkr.schemas import (
    IBKRAccountPayload,
    IBKRAuthStatusPayload,
    IBKRLedgerPayload,
    IBKRPositionPayload,
)
from app.brokers.types import BrokerAdapter


class MockIBKRClient:
    def __init__(self) -> None:
        self.updated_at = datetime(2026, 6, 6, tzinfo=UTC)

    async def get_auth_status(self) -> IBKRAuthStatusPayload:
        return IBKRAuthStatusPayload(
            authenticated=True,
            connected=True,
            competing=False,
            checkedAt=self.updated_at,
        )

    async def list_accounts(self) -> Sequence[IBKRAccountPayload]:
        return [
            IBKRAccountPayload(
                accountId="DU123456",
                displayName="IBKR Demo Account",
                baseCurrency="USD",
            )
        ]

    async def get_ledger(self, account_id: str) -> IBKRLedgerPayload:
        return IBKRLedgerPayload(
            accountId=account_id,
            netLiquidation=Decimal("2500.00"),
            cash=Decimal("1000.00"),
            buyingPower=Decimal("5000.00"),
            currency="USD",
            updatedAt=self.updated_at,
        )

    async def list_positions(self, account_id: str) -> Sequence[IBKRPositionPayload]:
        return [
            IBKRPositionPayload(
                accountId=account_id,
                symbol="AAPL",
                assetClass="stock",
                quantity=Decimal("10"),
                marketValue=Decimal("1800.50"),
                averageCost=Decimal("170.00"),
                costBasis=Decimal("1700.00"),
                unrealizedPnl=Decimal("100.50"),
                currency="USD",
                updatedAt=self.updated_at,
            )
        ]


def test_mock_ibkr_client_satisfies_contract() -> None:
    assert isinstance(MockIBKRClient(), IBKRClient)


def test_create_ibkr_adapter_satisfies_broker_contract() -> None:
    adapter = create_ibkr_adapter(MockIBKRClient())

    assert isinstance(adapter, BrokerAdapter)


def test_ibkr_adapter_refreshes_normalized_portfolio_snapshot() -> None:
    async def run_refresh() -> None:
        adapter = IBKRAdapter(MockIBKRClient())

        auth_status = await adapter.get_auth_status()
        result = await adapter.refresh_portfolio()
        capabilities = adapter.get_sync_capabilities()

        assert auth_status.status == "authenticated"
        assert result.accounts[0].account_id == "DU123456"
        assert result.balances[0].net_liquidation == Decimal("2500.00")
        assert result.positions[0].symbol == "AAPL"
        assert capabilities.supports_manual_refresh is True
        assert capabilities.supports_polling is False

    asyncio.run(run_refresh())


def test_map_auth_status_handles_reauth_degraded_and_disconnected() -> None:
    reauth_payload = IBKRAuthStatusPayload(authenticated=False, connected=True)
    degraded_payload = IBKRAuthStatusPayload(authenticated=True, connected=True, competing=True)
    disconnected_payload = IBKRAuthStatusPayload(authenticated=False, connected=False)

    assert map_auth_status(reauth_payload) == "reauth_required"
    assert map_auth_status(degraded_payload) == "degraded"
    assert map_auth_status(disconnected_payload) == "disconnected"
