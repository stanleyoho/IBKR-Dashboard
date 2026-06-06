from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class PortfolioRefreshRequest(BaseModel):
    broker: Literal["ibkr"] = "ibkr"


class PortfolioRefreshResponse(BaseModel):
    sync_job_id: UUID
    status: Literal["success", "failed", "partial"]
    account_count: int
    position_count: int
    finished_at: datetime


class BrokerAccountRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    broker: str
    account_id: str
    display_name: str
    base_currency: str
    auth_status: str
    last_synced_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


class BalanceSnapshotRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    broker_account_id: UUID
    net_liquidation: Decimal
    cash: Decimal
    buying_power: Decimal
    currency: str
    snapshot_at: datetime
    raw_payload: dict[str, object] = Field(default_factory=dict)
    created_at: datetime


class PositionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    broker_account_id: UUID
    symbol: str
    asset_class: str
    quantity: Decimal
    market_value: Decimal
    average_cost: Decimal
    cost_basis: Decimal
    unrealized_pnl: Decimal
    currency: str
    updated_at: datetime
    raw_payload: dict[str, object] = Field(default_factory=dict)


class OptionContractRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    position_id: UUID
    underlying_symbol: str
    expiration_date: date
    strike: Decimal
    right: str
    multiplier: int


class SyncJobRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    broker: str
    trigger_source: str
    status: str
    started_at: datetime
    finished_at: datetime | None = None
    error_message: str | None = None
    metadata: dict[str, object] = Field(default_factory=dict)


class PortfolioSnapshotRead(BaseModel):
    accounts: list[BrokerAccountRead] = Field(default_factory=list)
    balances: list[BalanceSnapshotRead] = Field(default_factory=list)
    positions: list[PositionRead] = Field(default_factory=list)
    last_synced_at: datetime | None = None
