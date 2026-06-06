from datetime import UTC, datetime

from fastapi.testclient import TestClient

from app.domain.reports.dependencies import get_daily_report_service
from app.domain.reports.schemas import (
    DailyReportRequest,
    DailyReportResponse,
    ReportSection,
    ReportType,
)
from app.main import create_app


class MockDailyReportService:
    async def generate_daily_report(self, request: DailyReportRequest) -> DailyReportResponse:
        return DailyReportResponse(
            report_type=ReportType.DAILY,
            title="Daily Market Brief",
            sections=[
                ReportSection(
                    section_id="market_brief",
                    heading="Market Brief",
                    facts=[f"Watchlist count is {len(request.watchlist)}."],
                    inferences=["Market mode is neutral."],
                    uncertainties=[],
                    guardrails=["Do not treat this report as an order instruction."],
                )
            ],
            generated_at=datetime(2026, 6, 6, tzinfo=UTC),
            disclaimer=(
                "This report is decision support, not financial advice or an order instruction."
            ),
        )


def test_daily_report_route_returns_report_sections() -> None:
    app = create_app()
    app.dependency_overrides[get_daily_report_service] = lambda: MockDailyReportService()
    client = TestClient(app)

    response = client.post(
        "/api/reports/daily",
        json={
            "portfolio_note": "Cash is intentionally high.",
            "macro_notes": ["CPI next week"],
            "watchlist": ["QQQ", "SOXS"],
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["report_type"] == "daily"
    assert payload["sections"][0]["section_id"] == "market_brief"
    assert payload["disclaimer"]
