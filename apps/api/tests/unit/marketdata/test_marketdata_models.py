from datetime import UTC, date, datetime
from decimal import Decimal

from app.domain.marketdata.models import MarketBarRecord, WatchlistSymbolRecord


def test_marketdata_models_define_table_contracts() -> None:
    watchlist_columns = WatchlistSymbolRecord.__table__.columns
    bar_columns = MarketBarRecord.__table__.columns

    assert WatchlistSymbolRecord.__tablename__ == "watchlist_symbols"
    assert MarketBarRecord.__tablename__ == "market_bars"
    assert "tags" in watchlist_columns
    assert "raw_payload" in bar_columns


def test_market_bar_record_stores_source_timestamp_and_payload() -> None:
    provider_timestamp = datetime(2026, 6, 6, tzinfo=UTC)

    bar = MarketBarRecord(
        symbol="QQQ",
        asset_class="etf",
        timeframe="1d",
        session="regular",
        bar_date=date(2026, 6, 5),
        open=Decimal("705.00"),
        high=Decimal("712.20"),
        low=Decimal("700.10"),
        close=Decimal("707.10"),
        volume=Decimal("51000000"),
        vwap=Decimal("706.40"),
        provider="fixture",
        provider_timestamp=provider_timestamp,
        is_adjusted=True,
        raw_payload={"symbol": "QQQ"},
    )

    assert bar.symbol == "QQQ"
    assert bar.provider == "fixture"
    assert bar.provider_timestamp == provider_timestamp
    assert bar.raw_payload == {"symbol": "QQQ"}
