from __future__ import annotations

from collections import defaultdict
from datetime import UTC, datetime
from decimal import ROUND_HALF_UP, Decimal

from app.domain.risk.classifiers import classify_symbol
from app.domain.risk.config import RiskRuleConfig
from app.domain.risk.schemas import (
    ExposureBreakdown,
    ExposureCalculationResult,
    MarketDataRiskInput,
    MarketMode,
    MarketSnapshotRiskInput,
    PortfolioRiskInput,
    RiskCategory,
    RiskRuleEvaluation,
    RiskRuleStatus,
    RiskSummary,
)

FIVE_PLACES = Decimal("0.00001")
DEFAULT_RISK_RULE_CONFIG = RiskRuleConfig()


def calculate_exposures(portfolio: PortfolioRiskInput) -> ExposureCalculationResult:
    position_total = sum((position.market_value for position in portfolio.positions), Decimal("0"))
    total_equity = portfolio.cash + position_total
    if total_equity == Decimal("0"):
        return ExposureCalculationResult(
            total_equity=Decimal("0"),
            cash=portfolio.cash,
            cash_ratio=Decimal("0"),
            exposures=[],
            exposure_by_category={},
        )

    category_values: dict[RiskCategory, Decimal] = defaultdict(lambda: Decimal("0"))
    category_symbols: dict[RiskCategory, list[str]] = defaultdict(list)

    for position in portfolio.positions:
        category = classify_symbol(position.symbol)
        category_values[category] += position.market_value
        category_symbols[category].append(position.symbol.upper())

    exposures = [
        ExposureBreakdown(
            category=category,
            market_value=market_value,
            ratio=_ratio(market_value, total_equity),
            symbols=category_symbols[category],
        )
        for category, market_value in category_values.items()
    ]
    exposure_by_category = {exposure.category: exposure for exposure in exposures}

    return ExposureCalculationResult(
        total_equity=total_equity,
        cash=portfolio.cash,
        cash_ratio=_ratio(portfolio.cash, total_equity),
        exposures=exposures,
        exposure_by_category=exposure_by_category,
    )


def evaluate_risk(
    portfolio: PortfolioRiskInput,
    market_data: MarketDataRiskInput,
    config: RiskRuleConfig = DEFAULT_RISK_RULE_CONFIG,
) -> RiskSummary:
    exposure_result = calculate_exposures(portfolio)
    rules = [
        _cash_buffer_rule(exposure_result, config),
        _leveraged_tech_rule(exposure_result, config),
        _high_beta_rule(exposure_result, config),
        _hedge_conflict_rule(exposure_result),
        _qqq_support_rule(market_data, config),
        _semiconductor_pressure_rule(market_data),
    ]
    rules.append(_soxs_trade_window_rule(rules))

    return RiskSummary(
        market_mode=_market_mode(rules),
        total_equity=exposure_result.total_equity,
        cash=exposure_result.cash,
        cash_ratio=exposure_result.cash_ratio,
        exposures=exposure_result.exposures,
        rules=rules,
        generated_at=datetime.now(UTC),
    )


def _cash_buffer_rule(
    exposure_result: ExposureCalculationResult, config: RiskRuleConfig
) -> RiskRuleEvaluation:
    ratio = exposure_result.cash_ratio
    if ratio >= config.cash_minimum_ratio:
        status = RiskRuleStatus.PASS
    elif ratio >= config.cash_warning_ratio:
        status = RiskRuleStatus.WARN
    else:
        status = RiskRuleStatus.FAIL
    return RiskRuleEvaluation(
        rule_id="cash_buffer",
        status=status,
        message="Cash buffer compared with Stanley's minimum reserve rule.",
        inputs={
            "cash_ratio": str(ratio),
            "minimum": str(config.cash_minimum_ratio),
            "warning": str(config.cash_warning_ratio),
        },
    )


def _leveraged_tech_rule(
    exposure_result: ExposureCalculationResult, config: RiskRuleConfig
) -> RiskRuleEvaluation:
    exposure = exposure_result.exposure_by_category.get(RiskCategory.LEVERAGED_TECH)
    ratio = exposure.ratio if exposure is not None else Decimal("0")
    if ratio > config.leveraged_tech_fail_ratio:
        status = RiskRuleStatus.FAIL
    elif ratio > config.leveraged_tech_warning_ratio:
        status = RiskRuleStatus.WARN
    else:
        status = RiskRuleStatus.PASS
    return RiskRuleEvaluation(
        rule_id="leveraged_tech_exposure",
        status=status,
        message="Leveraged technology exposure checked against risk limits.",
        inputs={
            "ratio": str(ratio),
            "warning": str(config.leveraged_tech_warning_ratio),
            "fail": str(config.leveraged_tech_fail_ratio),
        },
    )


def _high_beta_rule(
    exposure_result: ExposureCalculationResult, config: RiskRuleConfig
) -> RiskRuleEvaluation:
    exposure = exposure_result.exposure_by_category.get(RiskCategory.HIGH_BETA)
    ratio = exposure.ratio if exposure is not None else Decimal("0")
    if ratio > config.high_beta_fail_ratio:
        status = RiskRuleStatus.FAIL
    elif ratio > config.high_beta_warning_ratio:
        status = RiskRuleStatus.WARN
    else:
        status = RiskRuleStatus.PASS
    return RiskRuleEvaluation(
        rule_id="high_beta_satellite",
        status=status,
        message="High beta satellite exposure checked against risk limits.",
        inputs={
            "ratio": str(ratio),
            "warning": str(config.high_beta_warning_ratio),
            "fail": str(config.high_beta_fail_ratio),
        },
    )


def _hedge_conflict_rule(exposure_result: ExposureCalculationResult) -> RiskRuleEvaluation:
    has_hedge = RiskCategory.HEDGE in exposure_result.exposure_by_category
    has_long_tech = any(
        category in exposure_result.exposure_by_category
        for category in [
            RiskCategory.CORE_TECH,
            RiskCategory.LEVERAGED_TECH,
            RiskCategory.SEMICONDUCTOR,
        ]
    )
    status = RiskRuleStatus.WARN if has_hedge and has_long_tech else RiskRuleStatus.PASS
    return RiskRuleEvaluation(
        rule_id="hedge_conflict",
        status=status,
        message="SOXS or inverse hedge checked against long technology exposure.",
        inputs={"has_hedge": str(has_hedge), "has_long_tech": str(has_long_tech)},
    )


def _qqq_support_rule(
    market_data: MarketDataRiskInput, config: RiskRuleConfig
) -> RiskRuleEvaluation:
    qqq = _snapshot_by_symbol(market_data, "QQQ")
    latest_close = qqq.last_close if qqq is not None else None
    status = (
        RiskRuleStatus.PASS
        if latest_close is not None and latest_close >= config.qqq_support
        else RiskRuleStatus.FAIL
    )
    return RiskRuleEvaluation(
        rule_id="qqq_support",
        status=status,
        message="QQQ latest close compared with active support level.",
        inputs={"latest_close": str(latest_close), "support": str(config.qqq_support)},
    )


def _semiconductor_pressure_rule(market_data: MarketDataRiskInput) -> RiskRuleEvaluation:
    symbols = ["SOXX", "SMH"]
    broken = [
        symbol for symbol in symbols if _is_below_ma20(_snapshot_by_symbol(market_data, symbol))
    ]
    if len(broken) == 2:
        status = RiskRuleStatus.FAIL
    elif len(broken) == 1:
        status = RiskRuleStatus.WARN
    else:
        status = RiskRuleStatus.PASS
    return RiskRuleEvaluation(
        rule_id="semiconductor_pressure",
        status=status,
        message="SOXX and SMH checked against MA20 pressure.",
        inputs={"broken_symbols": ",".join(broken)},
    )


def _soxs_trade_window_rule(rules: list[RiskRuleEvaluation]) -> RiskRuleEvaluation:
    rules_by_id = {rule.rule_id: rule for rule in rules}
    qqq_failed = rules_by_id["qqq_support"].status == RiskRuleStatus.FAIL
    semis_failed = rules_by_id["semiconductor_pressure"].status == RiskRuleStatus.FAIL
    status = RiskRuleStatus.PASS if qqq_failed and semis_failed else RiskRuleStatus.WARN
    return RiskRuleEvaluation(
        rule_id="soxs_trade_window",
        status=status,
        message="SOXS window is short-term only and allowed only under defensive conditions.",
        inputs={"qqq_failed": str(qqq_failed), "semis_failed": str(semis_failed)},
    )


def _market_mode(rules: list[RiskRuleEvaluation]) -> MarketMode:
    rules_by_id = {rule.rule_id: rule for rule in rules}
    if (
        rules_by_id["qqq_support"].status == RiskRuleStatus.FAIL
        and rules_by_id["semiconductor_pressure"].status == RiskRuleStatus.FAIL
    ):
        return MarketMode.DEFENSE
    if all(rule.status == RiskRuleStatus.PASS for rule in rules):
        return MarketMode.OFFENSE
    return MarketMode.NEUTRAL


def _snapshot_by_symbol(
    market_data: MarketDataRiskInput, symbol: str
) -> MarketSnapshotRiskInput | None:
    for snapshot in market_data.snapshots:
        if snapshot.symbol.upper() == symbol:
            return snapshot
    return None


def _is_below_ma20(snapshot: MarketSnapshotRiskInput | None) -> bool:
    return (
        snapshot is not None
        and snapshot.last_close is not None
        and snapshot.ma20 is not None
        and snapshot.last_close < snapshot.ma20
    )


def _ratio(value: Decimal, total: Decimal) -> Decimal:
    if total == Decimal("0"):
        return Decimal("0")
    return (value / total).quantize(FIVE_PLACES, rounding=ROUND_HALF_UP)
