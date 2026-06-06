from decimal import Decimal

from app.domain.risk.engine import calculate_exposures
from app.domain.risk.schemas import PortfolioRiskInput, RiskCategory, RiskPositionInput


def test_calculate_exposures_tracks_cash_ratio_and_category_ratios() -> None:
    portfolio = PortfolioRiskInput(
        cash=Decimal("31000.00"),
        positions=[
            RiskPositionInput(symbol="QQQ", market_value=Decimal("7074.05")),
            RiskPositionInput(symbol="QLD", market_value=Decimal("1802.20")),
            RiskPositionInput(symbol="SOXS", market_value=Decimal("800.00")),
            RiskPositionInput(symbol="RCAT", market_value=Decimal("1256.00")),
        ],
    )

    result = calculate_exposures(portfolio)

    assert result.total_equity == Decimal("41932.25")
    assert result.cash == Decimal("31000.00")
    assert result.cash_ratio == Decimal("0.73929")
    assert result.exposure_by_category[RiskCategory.LEVERAGED_TECH].market_value == Decimal(
        "1802.20"
    )
    assert result.exposure_by_category[RiskCategory.HEDGE].symbols == ["SOXS"]
    assert result.exposure_by_category[RiskCategory.HIGH_BETA].symbols == ["RCAT"]


def test_calculate_exposures_handles_zero_equity() -> None:
    result = calculate_exposures(PortfolioRiskInput(cash=Decimal("0"), positions=[]))

    assert result.total_equity == Decimal("0")
    assert result.cash_ratio == Decimal("0")
    assert result.exposures == []
