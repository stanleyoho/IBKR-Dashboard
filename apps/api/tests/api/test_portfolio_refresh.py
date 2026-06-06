from datetime import UTC, datetime
from uuid import uuid4

from fastapi.testclient import TestClient

from app.domain.portfolio.dependencies import get_portfolio_sync_service
from app.domain.portfolio.schemas import PortfolioRefreshResponse
from app.main import create_app


class MockPortfolioSyncService:
    async def refresh_portfolio(self, trigger_source: str = "manual") -> PortfolioRefreshResponse:
        return PortfolioRefreshResponse(
            sync_job_id=uuid4(),
            status="success",
            account_count=1,
            position_count=2,
            finished_at=datetime(2026, 6, 6, tzinfo=UTC),
        )


def test_portfolio_refresh_route_returns_sync_result() -> None:
    app = create_app()
    app.dependency_overrides[get_portfolio_sync_service] = lambda: MockPortfolioSyncService()
    client = TestClient(app)

    response = client.post("/api/portfolio/refresh", json={"broker": "ibkr"})

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "success"
    assert payload["account_count"] == 1
    assert payload["position_count"] == 2
