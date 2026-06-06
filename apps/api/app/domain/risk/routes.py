from typing import Annotated

from fastapi import APIRouter, Depends

from app.domain.risk.dependencies import get_risk_summary_service
from app.domain.risk.schemas import RiskSummary
from app.domain.risk.summary_service import RiskSummaryService

router = APIRouter(prefix="/api/risk", tags=["risk"])


@router.get("/summary", response_model=RiskSummary)
async def get_risk_summary(
    risk_service: Annotated[RiskSummaryService, Depends(get_risk_summary_service)],
) -> RiskSummary:
    return await risk_service.get_summary()
