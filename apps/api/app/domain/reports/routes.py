from typing import Annotated

from fastapi import APIRouter, Depends

from app.domain.reports.daily_service import DailyReportService
from app.domain.reports.dependencies import get_daily_report_service
from app.domain.reports.schemas import DailyReportRequest, DailyReportResponse

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.post("/daily", response_model=DailyReportResponse)
async def generate_daily_report(
    request: DailyReportRequest,
    report_service: Annotated[DailyReportService, Depends(get_daily_report_service)],
) -> DailyReportResponse:
    return await report_service.generate_daily_report(request)
