from datetime import UTC, date, datetime
from decimal import Decimal

from app.domain.marketdata.schemas import (
    MarketBar,
    MarketDataRefreshRequest,
    MarketDataRefreshResponse,
    MarketSession,
    MarketSnapshot,
    WatchlistSymbol,
)


def test_marketdata_schemas_capture_source_and_freshness() -> None:
    provider_timestamp = datetime(2026, 6, 6, 12, 30, tzinfo=UTC)

    symbol = WatchlistSymbol(
        symbol="QQQ",
        name="Invesco QQQ Trust",
        asset_class="etf",
        exchange="NASDAQ",
        currency="USD",
        tags=["core", "index"],
    )
    bar = MarketBar(
        symbol="QQQ",
        asset_class="etf",
        timeframe="1d",
        session=MarketSession.REGULAR,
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
    snapshot = MarketSnapshot(
        symbol="QQQ",
        asset_class="etf",
        last_close=Decimal("707.10"),
        bar_date=date(2026, 6, 5),
        ma5=Decimal("715.20"),
        ma10=Decimal("709.80"),
        ma20=Decimal("698.40"),
        ma60=None,
        atr14=Decimal("9.35"),
        provider="fixture",
        freshness="delayed",
        computed_at=provider_timestamp,
    )
    request = MarketDataRefreshRequest(
        symbols=["qqq", "SOXX", "SMH", "SOXS"],
        timeframe="1d",
        lookback_days=90,
        provider="fixture",
    )

    assert symbol.symbol == "QQQ"
    assert bar.session == MarketSession.REGULAR
    assert bar.raw_payload["symbol"] == "QQQ"
    assert snapshot.ma60 is None
    assert request.symbols == ["QQQ", "SOXX", "SMH", "SOXS"]


def test_marketdata_refresh_response_reports_job_summary() -> None:
    response = MarketDataRefreshResponse(
        job_id="market-refresh-fixture",
        status="success",
        symbol_count=4,
        bar_count=8,
        finished_at=datetime(2026, 6, 6, tzinfo=UTC),
    )

    assert response.status == "success"
    assert response.symbol_count == 4
    assert response.bar_count == 8
