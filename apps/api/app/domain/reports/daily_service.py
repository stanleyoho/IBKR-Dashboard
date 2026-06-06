from __future__ import annotations

from app.domain.reports.generator import DailyReportGenerator
from app.domain.reports.schemas import DailyReportRequest, DailyReportResponse
from app.domain.risk.summary_service import RiskSummaryService


class DailyReportService:
    def __init__(
        self,
        generator: DailyReportGenerator,
        risk_summary_service: RiskSummaryService,
    ) -> None:
        self._generator = generator
        self._risk_summary_service = risk_summary_service

    async def generate_daily_report(self, request: DailyReportRequest) -> DailyReportResponse:
        risk_summary = await self._risk_summary_service.get_summary()
        return self._generator.generate(request, risk_summary)
