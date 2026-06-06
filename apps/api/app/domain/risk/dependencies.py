from app.domain.risk.summary_service import RiskSummaryService


def get_risk_summary_service() -> RiskSummaryService:
    return RiskSummaryService()
