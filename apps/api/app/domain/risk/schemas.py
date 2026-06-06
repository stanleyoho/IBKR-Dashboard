from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel, Field


class RiskCategory(StrEnum):
    CASH = "cash"
    CORE_TECH = "core_tech"
    LEVERAGED_TECH = "leveraged_tech"
    SEMICONDUCTOR = "semiconductor"
    HIGH_BETA = "high_beta"
    HEDGE = "hedge"
    SATELLITE = "satellite"


class RiskRuleStatus(StrEnum):
    PASS = "pass"
    WARN = "warn"
    FAIL = "fail"


class MarketMode(StrEnum):
    OFFENSE = "offense"
    NEUTRAL = "neutral"
    DEFENSE = "defense"


class ExposureBreakdown(BaseModel):
    category: RiskCategory
    market_value: Decimal
    ratio: Decimal
    symbols: list[str] = Field(default_factory=list)


class RiskRuleEvaluation(BaseModel):
    rule_id: str
    status: RiskRuleStatus
    message: str
    inputs: dict[str, str] = Field(default_factory=dict)


class RiskSummary(BaseModel):
    market_mode: MarketMode
    total_equity: Decimal
    cash: Decimal
    cash_ratio: Decimal
    exposures: list[ExposureBreakdown] = Field(default_factory=list)
    rules: list[RiskRuleEvaluation] = Field(default_factory=list)
    generated_at: datetime


class MarketSnapshotRiskInput(BaseModel):
    symbol: str
    last_close: Decimal | None = None
    ma20: Decimal | None = None
    freshness: str
    bar_date: object | None = None
    computed_at: datetime | None = None


class MarketDataRiskInput(BaseModel):
    snapshots: list[MarketSnapshotRiskInput] = Field(default_factory=list)


class RiskPositionInput(BaseModel):
    symbol: str
    market_value: Decimal


class PortfolioRiskInput(BaseModel):
    cash: Decimal
    positions: list[RiskPositionInput] = Field(default_factory=list)


class ExposureCalculationResult(BaseModel):
    total_equity: Decimal
    cash: Decimal
    cash_ratio: Decimal
    exposures: list[ExposureBreakdown] = Field(default_factory=list)
    exposure_by_category: dict[RiskCategory, ExposureBreakdown] = Field(default_factory=dict)
