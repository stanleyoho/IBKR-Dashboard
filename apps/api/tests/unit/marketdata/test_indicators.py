from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

from app.domain.marketdata.indicators import compute_technical_indicators
from app.domain.marketdata.schemas import MarketBar, MarketSession


def test_compute_technical_indicators_sorts_bars_and_calculates_ma_atr() -> None:
    bars = [
        _bar(day=day, close=Decimal(day), high=Decimal(day + 1), low=Decimal(day - 1))
        for day in range(1, 16)
    ]

    result = compute_technical_indicators(list(reversed(bars)))

    assert result.symbol == "QQQ"
    assert result.bar_date == date(2026, 6, 15)
    assert result.ma5 == Decimal("13.000000")
    assert result.ma10 == Decimal("10.500000")
    assert result.ma20 is None
    assert result.ma60 is None
    assert result.atr14 == Decimal("2.000000")
    assert result.source_bar_count == 15


def test_compute_technical_indicators_returns_nulls_when_history_is_short() -> None:
    bars = [_bar(day=1, close=Decimal("100"), high=Decimal("101"), low=Decimal("99"))]

    result = compute_technical_indicators(bars)

    assert result.ma5 is None
    assert result.ma10 is None
    assert result.atr14 is None
    assert result.source_bar_count == 1


def _bar(day: int, close: Decimal, high: Decimal, low: Decimal) -> MarketBar:
    return MarketBar(
        symbol="QQQ",
        asset_class="etf",
        timeframe="1d",
        session=MarketSession.REGULAR,
        bar_date=date(2026, 6, 1) + timedelta(days=day - 1),
        open=close,
        high=high,
        low=low,
        close=close,
        volume=Decimal("1000000"),
        vwap=close,
        provider="fixture",
        provider_timestamp=datetime(2026, 6, 6, tzinfo=UTC),
        is_adjusted=True,
        raw_payload={"day": day},
    )
