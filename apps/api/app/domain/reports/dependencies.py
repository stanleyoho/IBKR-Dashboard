from app.domain.reports.daily_service import DailyReportService
from app.domain.reports.generator import DailyReportGenerator
from app.domain.risk.summary_service import RiskSummaryService


def get_daily_report_service() -> DailyReportService:
    return DailyReportService(DailyReportGenerator(), RiskSummaryService())
