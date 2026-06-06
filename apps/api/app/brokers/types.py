from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import ClassVar, Literal, Protocol, runtime_checkable

BrokerId = Literal["ibkr"]
AuthSessionStatus = Literal["authenticated", "reauth_required", "degraded", "disconnected"]


@dataclass(frozen=True)
class BrokerSyncCapabilities:
    supports_manual_refresh: bool
    supports_polling: bool
    supports_streaming: bool


@dataclass(frozen=True)
class BrokerAuthStatus:
    broker: BrokerId
    status: AuthSessionStatus
    connected: bool
    authenticated: bool
    competing: bool
    checked_at: datetime
    message: str | None = None


@dataclass(frozen=True)
class BrokerAccountSnapshot:
    broker: BrokerId
    account_id: str
    display_name: str
    base_currency: str
    auth_status: AuthSessionStatus
    raw_payload: dict[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class BrokerBalanceSnapshot:
    broker: BrokerId
    account_id: str
    net_liquidation: Decimal
    cash: Decimal
    buying_power: Decimal
    currency: str
    updated_at: datetime
    raw_payload: dict[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class BrokerPositionSnapshot:
    broker: BrokerId
    account_id: str
    symbol: str
    asset_class: str
    quantity: Decimal
    market_value: Decimal
    average_cost: Decimal
    cost_basis: Decimal
    unrealized_pnl: Decimal
    currency: str
    updated_at: datetime
    raw_payload: dict[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class RefreshPortfolioResult:
    accounts: Sequence[BrokerAccountSnapshot]
    balances: Sequence[BrokerBalanceSnapshot]
    positions: Sequence[BrokerPositionSnapshot]


@runtime_checkable
class BrokerAdapter(Protocol):
    broker_id: ClassVar[BrokerId]

    async def get_auth_status(self) -> BrokerAuthStatus: ...

    async def list_accounts(self) -> Sequence[BrokerAccountSnapshot]: ...

    async def get_balances(self, account_id: str) -> BrokerBalanceSnapshot: ...

    async def list_positions(self, account_id: str) -> Sequence[BrokerPositionSnapshot]: ...

    async def refresh_portfolio(self) -> RefreshPortfolioResult: ...

    def get_sync_capabilities(self) -> BrokerSyncCapabilities: ...
