from __future__ import annotations

from decimal import Decimal

from app.domain.risk.engine import evaluate_risk
from app.domain.risk.schemas import (
    MarketDataRiskInput,
    MarketSnapshotRiskInput,
    PortfolioRiskInput,
    RiskPositionInput,
    RiskSummary,
)


class RiskSummaryService:
    async def get_summary(self) -> RiskSummary:
        return evaluate_risk(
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
                    MarketSnapshotRiskInput(
                        symbol="QQQ",
                        last_close=Decimal("707.10"),
                        ma20=Decimal("700.00"),
                        freshness="delayed",
                    ),
                    MarketSnapshotRiskInput(
                        symbol="SOXX",
                        last_close=Decimal("542.25"),
                        ma20=Decimal("540.00"),
                        freshness="delayed",
                    ),
                    MarketSnapshotRiskInput(
                        symbol="SMH",
                        last_close=Decimal("571.00"),
                        ma20=Decimal("570.00"),
                        freshness="delayed",
                    ),
                ]
            ),
        )
