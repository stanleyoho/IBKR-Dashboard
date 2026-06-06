from __future__ import annotations

from app.domain.risk.schemas import RiskCategory

CASH_SYMBOLS = {"SGOV", "BIL", "SHV", "CASH"}
CORE_TECH_SYMBOLS = {"QQQ", "GOOGL", "MSFT", "AMZN", "NVDA"}
LEVERAGED_TECH_SYMBOLS = {"QLD", "TQQQ"}
SEMICONDUCTOR_SYMBOLS = {"SOXX", "SMH", "NVDA", "MRVL", "GFS", "TSEM", "TSM"}
HEDGE_SYMBOLS = {"SOXS", "SQQQ", "PSQ"}
HIGH_BETA_SYMBOLS = {"RCAT", "ONDS", "LWLG", "SIVE", "BE", "BB", "TE"}


def classify_symbol(symbol: str) -> RiskCategory:
    normalized_symbol = symbol.upper()
    if normalized_symbol in CASH_SYMBOLS:
        return RiskCategory.CASH
    if normalized_symbol in HEDGE_SYMBOLS:
        return RiskCategory.HEDGE
    if normalized_symbol in LEVERAGED_TECH_SYMBOLS:
        return RiskCategory.LEVERAGED_TECH
    if normalized_symbol in SEMICONDUCTOR_SYMBOLS:
        return RiskCategory.SEMICONDUCTOR
    if normalized_symbol in CORE_TECH_SYMBOLS:
        return RiskCategory.CORE_TECH
    if normalized_symbol in HIGH_BETA_SYMBOLS:
        return RiskCategory.HIGH_BETA
    return RiskCategory.SATELLITE
