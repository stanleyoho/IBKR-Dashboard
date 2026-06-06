from datetime import UTC, datetime

from fastapi.testclient import TestClient

from app.domain.marketdata.dependencies import get_market_data_refresh_service
from app.domain.marketdata.schemas import MarketDataRefreshResponse
from app.main import create_app


class MockMarketDataRefreshService:
    async def refresh_market_data(
        self,
        *,
        symbols: list[str],
        lookback_days: int,
        provider: str,
    ) -> MarketDataRefreshResponse:
        return MarketDataRefreshResponse(
            job_id="market-refresh-fixture",
            status="success",
            symbol_count=len(symbols),
            bar_count=len(symbols) * 2,
            finished_at=datetime(2026, 6, 6, tzinfo=UTC),
        )


def test_marketdata_refresh_route_returns_job_summary() -> None:
    app = create_app()
    app.dependency_overrides[get_market_data_refresh_service] = lambda: (
        MockMarketDataRefreshService()
    )
    client = TestClient(app)

    response = client.post(
        "/api/market/refresh",
        json={"symbols": ["QQQ", "SOXX"], "lookback_days": 30, "provider": "fixture"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "success"
    assert payload["symbol_count"] == 2
    assert payload["bar_count"] == 4
