from datetime import UTC, datetime
from decimal import Decimal

from app.domain.reports.generator import DailyReportGenerator
from app.domain.reports.schemas import DailyReportRequest
from app.domain.risk.schemas import (
    ExposureBreakdown,
    MarketMode,
    RiskCategory,
    RiskRuleEvaluation,
    RiskRuleStatus,
    RiskSummary,
)


def test_generator_creates_defense_report_with_guardrails_and_uncertainties() -> None:
    report = DailyReportGenerator().generate(
        DailyReportRequest(watchlist=["QQQ", "SOXS"], macro_notes=[]),
        _risk_summary(MarketMode.DEFENSE),
    )

    sections_by_id = {section.section_id: section for section in report.sections}
    assert report.title == "Daily Market Brief"
    assert sections_by_id["market_brief"].inferences == [
        "Market mode is defense based on current rule evaluations."
    ]
    assert (
        "External macro/news notes were not provided."
        in sections_by_id["market_brief"].uncertainties
    )
    assert (
        "Do not add long exposure while defense rules are active."
        in sections_by_id["trade_playbook"].guardrails
    )
    assert report.disclaimer


def test_generator_surfaces_hedge_conflict_in_action_plan() -> None:
    report = DailyReportGenerator().generate(
        DailyReportRequest(
            portfolio_note="Cash is intentionally high.",
            macro_notes=["CPI next week"],
            watchlist=["QQQ", "QLD", "SOXS"],
        ),
        _risk_summary(MarketMode.NEUTRAL),
    )

    action_plan = next(
        section for section in report.sections if section.section_id == "action_plan"
    )
    assert "hedge_conflict is warn." in action_plan.facts
    assert (
        "Review SOXS against long technology exposure before adding risk." in action_plan.inferences
    )


def _risk_summary(mode: MarketMode) -> RiskSummary:
    return RiskSummary(
        market_mode=mode,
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
                rule_id="cash_buffer",
                status=RiskRuleStatus.PASS,
                message="Cash buffer compared with Stanley's minimum reserve rule.",
                inputs={"cash_ratio": "0.73929"},
            ),
            RiskRuleEvaluation(
                rule_id="hedge_conflict",
                status=RiskRuleStatus.WARN,
                message="SOXS or inverse hedge checked against long technology exposure.",
                inputs={"has_hedge": "True", "has_long_tech": "True"},
            ),
        ],
        generated_at=datetime(2026, 6, 6, tzinfo=UTC),
    )
