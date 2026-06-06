from datetime import UTC, datetime

from app.domain.reports.schemas import (
    DailyReportRequest,
    DailyReportResponse,
    ReportSection,
    ReportType,
)


def test_daily_report_schema_round_trip() -> None:
    generated_at = datetime(2026, 6, 6, tzinfo=UTC)

    request = DailyReportRequest(
        portfolio_note="Cash is intentionally high.",
        macro_notes=["CPI next week"],
        watchlist=["QQQ", "SOXX", "SMH", "SOXS"],
    )
    response = DailyReportResponse(
        report_type=ReportType.DAILY,
        title="Daily Market Brief",
        sections=[
            ReportSection(
                section_id="market_brief",
                heading="Market Brief",
                facts=["QQQ remains above the active support input."],
                inferences=["Market mode is neutral."],
                uncertainties=["External news feed is not connected."],
                guardrails=["Do not treat this report as an order instruction."],
            )
        ],
        generated_at=generated_at,
        disclaimer="This report is decision support, not financial advice or an order instruction.",
    )

    assert request.watchlist == ["QQQ", "SOXX", "SMH", "SOXS"]
    assert response.report_type == ReportType.DAILY
    assert response.sections[0].section_id == "market_brief"
    assert response.disclaimer
