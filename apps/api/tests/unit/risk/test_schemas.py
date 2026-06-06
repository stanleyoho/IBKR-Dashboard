from datetime import UTC, datetime
from decimal import Decimal

from app.domain.risk.schemas import (
    ExposureBreakdown,
    MarketMode,
    RiskCategory,
    RiskRuleEvaluation,
    RiskRuleStatus,
    RiskSummary,
)


def test_risk_summary_schema_round_trip() -> None:
    generated_at = datetime(2026, 6, 6, tzinfo=UTC)

    summary = RiskSummary(
        market_mode=MarketMode.NEUTRAL,
        total_equity=Decimal("100000.00"),
        cash=Decimal("31000.00"),
        cash_ratio=Decimal("0.31"),
        exposures=[
            ExposureBreakdown(
                category=RiskCategory.LEVERAGED_TECH,
                market_value=Decimal("1800.00"),
                ratio=Decimal("0.018"),
                symbols=["QLD"],
            )
        ],
        rules=[
            RiskRuleEvaluation(
                rule_id="cash_buffer",
                status=RiskRuleStatus.PASS,
                message="Cash ratio is above minimum buffer.",
                inputs={"cash_ratio": "0.31", "minimum": "0.30"},
            )
        ],
        generated_at=generated_at,
    )

    assert summary.market_mode == MarketMode.NEUTRAL
    assert summary.exposures[0].category == RiskCategory.LEVERAGED_TECH
    assert summary.rules[0].status == RiskRuleStatus.PASS
