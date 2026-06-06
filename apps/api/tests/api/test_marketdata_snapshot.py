from datetime import UTC, date, datetime
from decimal import Decimal

from fastapi.testclient import TestClient

from app.domain.marketdata.dependencies import get_market_data_snapshot_service
from app.domain.marketdata.schemas import MarketSnapshot, WatchlistSymbol
from app.main import create_app


class MockMarketDataSnapshotService:
    async def get_watchlist(self) -> list[WatchlistSymbol]:
        return [
            WatchlistSymbol(
                symbol="QQQ",
                name="Invesco QQQ Trust",
                asset_class="etf",
                exchange="NASDAQ",
                currency="USD",
                tags=["core", "index"],
            )
        ]

    async def get_snapshots(self, symbols: list[str]) -> list[MarketSnapshot]:
        return [
            MarketSnapshot(
                symbol=symbol,
                asset_class="etf",
                last_close=Decimal("707.10") if symbol == "QQQ" else None,
                bar_date=date(2026, 6, 5) if symbol == "QQQ" else None,
                ma5=Decimal("705.00") if symbol == "QQQ" else None,
                ma10=None,
                ma20=None,
                ma60=None,
                atr14=None,
                provider="fixture" if symbol == "QQQ" else None,
                freshness="delayed" if symbol == "QQQ" else "missing_data",
                computed_at=datetime(2026, 6, 6, tzinfo=UTC) if symbol == "QQQ" else None,
            )
            for symbol in symbols
        ]


def test_marketdata_watchlist_route_returns_symbols() -> None:
    app = create_app()
    app.dependency_overrides[get_market_data_snapshot_service] = lambda: (
        MockMarketDataSnapshotService()
    )
    client = TestClient(app)

    response = client.get("/api/market/watchlist")

    assert response.status_code == 200
    assert response.json()["symbols"][0]["symbol"] == "QQQ"


def test_marketdata_snapshot_route_marks_missing_data() -> None:
    app = create_app()
    app.dependency_overrides[get_market_data_snapshot_service] = lambda: (
        MockMarketDataSnapshotService()
    )
    client = TestClient(app)

    response = client.get("/api/market/snapshot?symbols=QQQ,MISSING")

    assert response.status_code == 200
    payload = response.json()
    assert payload["snapshots"][0]["symbol"] == "QQQ"
    assert payload["snapshots"][1]["symbol"] == "MISSING"
    assert payload["snapshots"][1]["freshness"] == "missing_data"
