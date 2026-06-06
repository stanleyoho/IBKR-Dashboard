from datetime import UTC, date, datetime
from decimal import Decimal

from app.domain.risk.engine import evaluate_risk
from app.domain.risk.schemas import (
    MarketDataRiskInput,
    MarketMode,
    MarketSnapshotRiskInput,
    PortfolioRiskInput,
    RiskPositionInput,
    RiskRuleStatus,
)


def test_evaluate_risk_marks_hedge_conflict_and_neutral_market() -> None:
    result = evaluate_risk(
        PortfolioRiskInput(
            cash=Decimal("31000"),
            positions=[
                RiskPositionInput(symbol="QQQ", market_value=Decimal("7074.05")),
                RiskPositionInput(symbol="QLD", market_value=Decimal("1802.20")),
                RiskPositionInput(symbol="SOXS", market_value=Decimal("800.00")),
            ],
        ),
        MarketDataRiskInput(
            snapshots=[
                _snapshot("QQQ", close="707.10", ma20="700.00"),
                _snapshot("SOXX", close="542.25", ma20="540.00"),
                _snapshot("SMH", close="571.00", ma20="570.00"),
            ]
        ),
    )

    rules_by_id = {rule.rule_id: rule for rule in result.rules}
    assert result.market_mode == MarketMode.NEUTRAL
    assert rules_by_id["cash_buffer"].status == RiskRuleStatus.PASS
    assert rules_by_id["hedge_conflict"].status == RiskRuleStatus.WARN
    assert rules_by_id["qqq_support"].status == RiskRuleStatus.PASS
    assert rules_by_id["semiconductor_pressure"].status == RiskRuleStatus.PASS


def test_evaluate_risk_enters_defense_when_qqq_breaks_and_semis_fail() -> None:
    result = evaluate_risk(
        PortfolioRiskInput(
            cash=Decimal("8000"),
            positions=[
                RiskPositionInput(symbol="QLD", market_value=Decimal("22000")),
                RiskPositionInput(symbol="RCAT", market_value=Decimal("12000")),
            ],
        ),
        MarketDataRiskInput(
            snapshots=[
                _snapshot("QQQ", close="695.00", ma20="700.00"),
                _snapshot("SOXX", close="530.00", ma20="540.00"),
                _snapshot("SMH", close="560.00", ma20="570.00"),
            ]
        ),
    )

    rules_by_id = {rule.rule_id: rule for rule in result.rules}
    assert result.market_mode == MarketMode.DEFENSE
    assert rules_by_id["cash_buffer"].status == RiskRuleStatus.WARN
    assert rules_by_id["leveraged_tech_exposure"].status == RiskRuleStatus.FAIL
    assert rules_by_id["high_beta_satellite"].status == RiskRuleStatus.FAIL
    assert rules_by_id["qqq_support"].status == RiskRuleStatus.FAIL
    assert rules_by_id["semiconductor_pressure"].status == RiskRuleStatus.FAIL
    assert rules_by_id["soxs_trade_window"].status == RiskRuleStatus.PASS


def _snapshot(symbol: str, close: str, ma20: str) -> MarketSnapshotRiskInput:
    return MarketSnapshotRiskInput(
        symbol=symbol,
        last_close=Decimal(close),
        ma20=Decimal(ma20),
        freshness="delayed",
        bar_date=date(2026, 6, 5),
        computed_at=datetime(2026, 6, 6, tzinfo=UTC),
    )
