from app.domain.risk.classifiers import classify_symbol
from app.domain.risk.schemas import RiskCategory


def test_classify_core_and_leveraged_tech_symbols() -> None:
    assert classify_symbol("QQQ") == RiskCategory.CORE_TECH
    assert classify_symbol("QLD") == RiskCategory.LEVERAGED_TECH


def test_classify_semiconductor_hedge_cash_and_high_beta_symbols() -> None:
    assert classify_symbol("SOXX") == RiskCategory.SEMICONDUCTOR
    assert classify_symbol("SMH") == RiskCategory.SEMICONDUCTOR
    assert classify_symbol("SOXS") == RiskCategory.HEDGE
    assert classify_symbol("SGOV") == RiskCategory.CASH
    assert classify_symbol("RCAT") == RiskCategory.HIGH_BETA


def test_unknown_symbols_default_to_satellite() -> None:
    assert classify_symbol("UNKNOWN") == RiskCategory.SATELLITE
