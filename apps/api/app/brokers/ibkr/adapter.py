from __future__ import annotations

from collections.abc import Sequence
from datetime import UTC, datetime
from typing import ClassVar

from app.brokers.ibkr.client import IBKRClient
from app.brokers.ibkr.schemas import IBKRAuthStatusPayload
from app.brokers.types import (
    AuthSessionStatus,
    BrokerAccountSnapshot,
    BrokerAdapter,
    BrokerAuthStatus,
    BrokerBalanceSnapshot,
    BrokerId,
    BrokerPositionSnapshot,
    BrokerSyncCapabilities,
    RefreshPortfolioResult,
)


def map_auth_status(payload: IBKRAuthStatusPayload) -> AuthSessionStatus:
    if payload.competing:
        return "degraded"
    if payload.authenticated and payload.connected:
        return "authenticated"
    if payload.connected:
        return "reauth_required"
    return "disconnected"


class IBKRAdapter:
    broker_id: ClassVar[BrokerId] = "ibkr"

    def __init__(self, client: IBKRClient) -> None:
        self._client = client

    async def get_auth_status(self) -> BrokerAuthStatus:
        payload = await self._client.get_auth_status()
        checked_at = payload.checked_at or datetime.now(UTC)

        return BrokerAuthStatus(
            broker=self.broker_id,
            status=map_auth_status(payload),
            connected=payload.connected,
            authenticated=payload.authenticated,
            competing=payload.competing,
            checked_at=checked_at,
            message=payload.message,
        )

    async def list_accounts(self) -> Sequence[BrokerAccountSnapshot]:
        auth_status = await self.get_auth_status()
        accounts = await self._client.list_accounts()

        return [
            BrokerAccountSnapshot(
                broker=self.broker_id,
                account_id=account.account_id,
                display_name=account.display_name,
                base_currency=account.base_currency,
                auth_status=auth_status.status,
                raw_payload=account.model_dump(mode="json", by_alias=True),
            )
            for account in accounts
        ]

    async def get_balances(self, account_id: str) -> BrokerBalanceSnapshot:
        ledger = await self._client.get_ledger(account_id)

        return BrokerBalanceSnapshot(
            broker=self.broker_id,
            account_id=ledger.account_id,
            net_liquidation=ledger.net_liquidation,
            cash=ledger.cash,
            buying_power=ledger.buying_power,
            currency=ledger.currency,
            updated_at=ledger.updated_at,
            raw_payload=ledger.model_dump(mode="json", by_alias=True),
        )

    async def list_positions(self, account_id: str) -> Sequence[BrokerPositionSnapshot]:
        positions = await self._client.list_positions(account_id)

        return [
            BrokerPositionSnapshot(
                broker=self.broker_id,
                account_id=position.account_id,
                symbol=position.symbol,
                asset_class=position.asset_class,
                quantity=position.quantity,
                market_value=position.market_value,
                average_cost=position.average_cost,
                cost_basis=position.cost_basis,
                unrealized_pnl=position.unrealized_pnl,
                currency=position.currency,
                updated_at=position.updated_at,
                raw_payload=position.model_dump(mode="json", by_alias=True),
            )
            for position in positions
        ]

    async def refresh_portfolio(self) -> RefreshPortfolioResult:
        accounts = list(await self.list_accounts())
        balances: list[BrokerBalanceSnapshot] = []
        positions: list[BrokerPositionSnapshot] = []

        for account in accounts:
            balances.append(await self.get_balances(account.account_id))
            positions.extend(await self.list_positions(account.account_id))

        return RefreshPortfolioResult(accounts=accounts, balances=balances, positions=positions)

    def get_sync_capabilities(self) -> BrokerSyncCapabilities:
        return BrokerSyncCapabilities(
            supports_manual_refresh=True,
            supports_polling=False,
            supports_streaming=False,
        )


def create_ibkr_adapter(client: IBKRClient) -> BrokerAdapter:
    return IBKRAdapter(client)
