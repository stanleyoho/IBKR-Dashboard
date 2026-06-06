from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class MarketSession(StrEnum):
    REGULAR = "regular"
    PRE_MARKET = "pre_market"
    AFTER_HOURS = "after_hours"
    DELAYED = "delayed"


class WatchlistSymbol(BaseModel):
    symbol: str
    name: str
    asset_class: str
    exchange: str
    currency: str
    tags: list[str] = Field(default_factory=list)

    @field_validator("symbol", mode="before")
    @classmethod
    def normalize_symbol(cls, value: object) -> object:
        if isinstance(value, str):
            return value.upper()
        return value


class MarketBar(BaseModel):
    model_config = ConfigDict(frozen=True)

    symbol: str
    asset_class: str
    timeframe: Literal["1d"] = "1d"
    session: MarketSession
    bar_date: date
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: Decimal
    vwap: Decimal | None = None
    provider: str
    provider_timestamp: datetime
    is_adjusted: bool = True
    raw_payload: dict[str, object] = Field(default_factory=dict)

    @field_validator("symbol", mode="before")
    @classmethod
    def normalize_symbol(cls, value: object) -> object:
        if isinstance(value, str):
            return value.upper()
        return value


class MarketSnapshot(BaseModel):
    symbol: str
    asset_class: str
    last_close: Decimal | None = None
    bar_date: date | None = None
    ma5: Decimal | None = None
    ma10: Decimal | None = None
    ma20: Decimal | None = None
    ma60: Decimal | None = None
    atr14: Decimal | None = None
    provider: str | None = None
    freshness: Literal["regular", "pre_market", "after_hours", "delayed", "missing_data"]
    computed_at: datetime | None = None

    @field_validator("symbol", mode="before")
    @classmethod
    def normalize_symbol(cls, value: object) -> object:
        if isinstance(value, str):
            return value.upper()
        return value


class WatchlistResponse(BaseModel):
    symbols: list[WatchlistSymbol] = Field(default_factory=list)


class MarketSnapshotResponse(BaseModel):
    snapshots: list[MarketSnapshot] = Field(default_factory=list)


class MarketDataRefreshRequest(BaseModel):
    symbols: list[str]
    timeframe: Literal["1d"] = "1d"
    lookback_days: int = Field(default=90, ge=1, le=500)
    provider: Literal["fixture"] = "fixture"

    @field_validator("symbols", mode="before")
    @classmethod
    def normalize_symbols(cls, value: object) -> object:
        if isinstance(value, list):
            return [item.upper() if isinstance(item, str) else item for item in value]
        return value


class MarketDataRefreshResponse(BaseModel):
    job_id: str
    status: Literal["success", "failed", "partial"]
    symbol_count: int
    bar_count: int
    finished_at: datetime
