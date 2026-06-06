from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class RiskRuleConfig:
    cash_minimum_ratio: Decimal = Decimal("0.30")
    cash_warning_ratio: Decimal = Decimal("0.15")
    leveraged_tech_warning_ratio: Decimal = Decimal("0.20")
    leveraged_tech_fail_ratio: Decimal = Decimal("0.35")
    high_beta_warning_ratio: Decimal = Decimal("0.15")
    high_beta_fail_ratio: Decimal = Decimal("0.25")
    qqq_support: Decimal = Decimal("700")
