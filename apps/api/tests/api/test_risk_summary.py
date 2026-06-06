from datetime import UTC, datetime
from decimal import Decimal

from fastapi.testclient import TestClient

from app.domain.risk.dependencies import get_risk_summary_service
from app.domain.risk.schemas import (
    ExposureBreakdown,
    MarketMode,
    RiskCategory,
    RiskRuleEvaluation,
    RiskRuleStatus,
    RiskSummary,
)
from app.main import create_app


class MockRiskSummaryService:
    async def get_summary(self) -> RiskSummary:
        return RiskSummary(
            market_mode=MarketMode.NEUTRAL,
            total_equity=Decimal("41932.25"),
            cash=Decimal("31000.00"),
            cash_ratio=Decimal("0.73929"),
            exposures=[
                ExposureBreakdown(
                    category=RiskCategory.LEVERAGED_TECH,
                    market_value=Decimal("1802.20"),
                    ratio=Decimal("0.04298"),
                    symbols=["QLD"],
                )
            ],
            rules=[
                RiskRuleEvaluation(
                    rule_id="hedge_conflict",
                    status=RiskRuleStatus.WARN,
                    message="SOXS or inverse hedge checked against long technology exposure.",
                    inputs={"has_hedge": "True", "has_long_tech": "True"},
                )
            ],
            generated_at=datetime(2026, 6, 6, tzinfo=UTC),
        )


def test_risk_summary_route_returns_rules_and_exposures() -> None:
    app = create_app()
    app.dependency_overrides[get_risk_summary_service] = lambda: MockRiskSummaryService()
    client = TestClient(app)

    response = client.get("/api/risk/summary")

    assert response.status_code == 200
    payload = response.json()
    assert payload["market_mode"] == "neutral"
    assert payload["exposures"][0]["category"] == "leveraged_tech"
    assert payload["rules"][0]["rule_id"] == "hedge_conflict"
    assert payload["rules"][0]["status"] == "warn"
