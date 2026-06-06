from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal

from app.domain.marketdata.schemas import MarketBar

SIX_PLACES = Decimal("0.000001")


@dataclass(frozen=True)
class TechnicalIndicatorValue:
    symbol: str
    asset_class: str
    timeframe: str
    bar_date: date
    ma5: Decimal | None
    ma10: Decimal | None
    ma20: Decimal | None
    ma60: Decimal | None
    atr14: Decimal | None
    source_bar_count: int
    computed_at: datetime | None = None


def compute_technical_indicators(bars: list[MarketBar]) -> TechnicalIndicatorValue:
    if not bars:
        raise ValueError("At least one market bar is required")

    ordered_bars = sorted(bars, key=lambda bar: bar.bar_date)
    latest_bar = ordered_bars[-1]
    closes = [bar.close for bar in ordered_bars]

    return TechnicalIndicatorValue(
        symbol=latest_bar.symbol,
        asset_class=latest_bar.asset_class,
        timeframe=latest_bar.timeframe,
        bar_date=latest_bar.bar_date,
        ma5=_moving_average(closes, 5),
        ma10=_moving_average(closes, 10),
        ma20=_moving_average(closes, 20),
        ma60=_moving_average(closes, 60),
        atr14=_average_true_range(ordered_bars, 14),
        source_bar_count=len(ordered_bars),
    )


def _moving_average(values: list[Decimal], period: int) -> Decimal | None:
    if len(values) < period:
        return None
    return _quantize(sum(values[-period:]) / Decimal(period))


def _average_true_range(bars: list[MarketBar], period: int) -> Decimal | None:
    if len(bars) < period + 1:
        return None

    true_ranges: list[Decimal] = []
    for index in range(len(bars) - period, len(bars)):
        current = bars[index]
        previous_close = bars[index - 1].close
        true_ranges.append(
            max(
                current.high - current.low,
                abs(current.high - previous_close),
                abs(current.low - previous_close),
            )
        )

    return _quantize(sum(true_ranges) / Decimal(period))


def _quantize(value: Decimal) -> Decimal:
    return value.quantize(SIX_PLACES, rounding=ROUND_HALF_UP)
