from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class IBKRPayload(BaseModel):
    model_config = ConfigDict(extra="ignore", populate_by_name=True)


class IBKRAuthStatusPayload(IBKRPayload):
    authenticated: bool = False
    connected: bool = False
    competing: bool = False
    message: str | None = None
    checked_at: datetime | None = Field(default=None, alias="checkedAt")


class IBKRAccountPayload(IBKRPayload):
    account_id: str = Field(alias="accountId")
    display_name: str = Field(default="", alias="displayName")
    base_currency: str = Field(default="USD", alias="baseCurrency")


class IBKRLedgerPayload(IBKRPayload):
    account_id: str = Field(alias="accountId")
    net_liquidation: Decimal = Field(alias="netLiquidation")
    cash: Decimal
    buying_power: Decimal = Field(alias="buyingPower")
    currency: str = "USD"
    updated_at: datetime = Field(alias="updatedAt")


class IBKRPositionPayload(IBKRPayload):
    account_id: str = Field(alias="accountId")
    symbol: str
    asset_class: str = Field(default="stock", alias="assetClass")
    quantity: Decimal
    market_value: Decimal = Field(alias="marketValue")
    average_cost: Decimal = Field(default=Decimal("0"), alias="averageCost")
    cost_basis: Decimal = Field(default=Decimal("0"), alias="costBasis")
    unrealized_pnl: Decimal = Field(default=Decimal("0"), alias="unrealizedPnl")
    currency: str = "USD"
    updated_at: datetime = Field(alias="updatedAt")


def parse_ibkr_payload[T: IBKRPayload](schema_type: type[T], payload: dict[str, Any]) -> T:
    return schema_type.model_validate(payload)
