from collections.abc import Sequence
from datetime import UTC, date, datetime
from decimal import Decimal

import pytest

from app.domain.marketdata.models import (
    MarketBarRecord,
    TechnicalIndicatorRecord,
    WatchlistSymbolRecord,
)
from app.domain.marketdata.snapshot_service import MarketDataSnapshotService


@pytest.mark.anyio
async def test_snapshot_service_returns_watchlist_symbols() -> None:
    service = MarketDataSnapshotService(FakeSnapshotRepository())

    symbols = await service.get_watchlist()

    assert symbols[0].symbol == "QQQ"
    assert symbols[0].tags == ["core", "index"]


@pytest.mark.anyio
async def test_snapshot_service_marks_missing_data_without_error() -> None:
    service = MarketDataSnapshotService(FakeSnapshotRepository())

    snapshots = await service.get_snapshots(["QQQ", "MISSING"])

    assert snapshots[0].symbol == "QQQ"
    assert snapshots[0].last_close == Decimal("707.100000")
    assert snapshots[0].ma5 == Decimal("705.000000")
    assert snapshots[1].symbol == "MISSING"
    assert snapshots[1].freshness == "missing_data"
    assert snapshots[1].last_close is None


class FakeSnapshotRepository:
    async def list_watchlist_symbols(self) -> Sequence[WatchlistSymbolRecord]:
        return [
            WatchlistSymbolRecord(
                symbol="QQQ",
                name="Invesco QQQ Trust",
                asset_class="etf",
                exchange="NASDAQ",
                currency="USD",
                tags=["core", "index"],
            )
        ]

    async def list_latest_bars(
        self, symbols: Sequence[str], *, timeframe: str
    ) -> Sequence[MarketBarRecord]:
        if "QQQ" not in symbols:
            return []
        return [
            MarketBarRecord(
                symbol="QQQ",
                asset_class="etf",
                timeframe=timeframe,
                session="delayed",
                bar_date=date(2026, 6, 5),
                open=Decimal("705.000000"),
                high=Decimal("712.200000"),
                low=Decimal("700.100000"),
                close=Decimal("707.100000"),
                volume=Decimal("51000000"),
                vwap=Decimal("706.400000"),
                provider="fixture",
                provider_timestamp=datetime(2026, 6, 6, tzinfo=UTC),
                raw_payload={"symbol": "QQQ"},
            )
        ]

    async def list_latest_indicators(
        self, symbols: Sequence[str], *, timeframe: str
    ) -> Sequence[TechnicalIndicatorRecord]:
        if "QQQ" not in symbols:
            return []
        return [
            TechnicalIndicatorRecord(
                symbol="QQQ",
                asset_class="etf",
                timeframe=timeframe,
                bar_date=date(2026, 6, 5),
                ma5=Decimal("705.000000"),
                ma10=Decimal("702.000000"),
                ma20=None,
                ma60=None,
                atr14=Decimal("8.500000"),
                source_bar_count=15,
                computed_at=datetime(2026, 6, 6, tzinfo=UTC),
            )
        ]
