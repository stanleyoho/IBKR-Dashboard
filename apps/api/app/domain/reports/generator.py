from __future__ import annotations

from datetime import UTC, datetime

from app.domain.reports.schemas import (
    DailyReportRequest,
    DailyReportResponse,
    ReportSection,
    ReportType,
)
from app.domain.risk.schemas import MarketMode, RiskRuleStatus, RiskSummary

REPORT_DISCLAIMER = "This report is decision support, not financial advice or an order instruction."


class DailyReportGenerator:
    def generate(
        self,
        request: DailyReportRequest,
        risk_summary: RiskSummary,
    ) -> DailyReportResponse:
        return DailyReportResponse(
            report_type=ReportType.DAILY,
            title="Daily Market Brief",
            sections=[
                self._market_brief(request, risk_summary),
                self._portfolio_risk(risk_summary),
                self._action_plan(risk_summary),
                self._trade_playbook(risk_summary),
            ],
            generated_at=datetime.now(UTC),
            disclaimer=REPORT_DISCLAIMER,
        )

    def _market_brief(
        self, request: DailyReportRequest, risk_summary: RiskSummary
    ) -> ReportSection:
        uncertainties = []
        if not request.macro_notes:
            uncertainties.append("External macro/news notes were not provided.")

        return ReportSection(
            section_id="market_brief",
            heading="Market Brief",
            facts=[f"Risk engine generated at {risk_summary.generated_at.isoformat()}."],
            inferences=[
                "Market mode is "
                f"{risk_summary.market_mode.value} based on current rule evaluations."
            ],
            uncertainties=uncertainties,
            guardrails=["Do not treat this report as a guarantee of market direction."],
        )

    def _portfolio_risk(self, risk_summary: RiskSummary) -> ReportSection:
        exposure_facts = [
            f"{exposure.category.value} exposure is {exposure.ratio} "
            f"across {', '.join(exposure.symbols)}."
            for exposure in risk_summary.exposures
        ]
        return ReportSection(
            section_id="portfolio_risk",
            heading="Portfolio Risk",
            facts=[
                f"Cash ratio is {risk_summary.cash_ratio}.",
                *exposure_facts,
            ],
            inferences=["Cash and category exposures define available risk budget."],
            uncertainties=["Portfolio values depend on the latest broker snapshot freshness."],
            guardrails=["Avoid increasing position size when risk rules are warning or failing."],
        )

    def _action_plan(self, risk_summary: RiskSummary) -> ReportSection:
        facts = [f"{rule.rule_id} is {rule.status.value}." for rule in risk_summary.rules]
        inferences = []
        if self._rule_status(risk_summary, "hedge_conflict") == RiskRuleStatus.WARN:
            inferences.append("Review SOXS against long technology exposure before adding risk.")
        if self._rule_status(risk_summary, "cash_buffer") == RiskRuleStatus.PASS:
            inferences.append("Cash buffer allows patience and staged entries.")

        return ReportSection(
            section_id="action_plan",
            heading="Action Plan",
            facts=facts,
            inferences=inferences,
            uncertainties=["Action plan does not include live news or event calendar yet."],
            guardrails=["Use rules as constraints; final sizing remains a human decision."],
        )

    def _trade_playbook(self, risk_summary: RiskSummary) -> ReportSection:
        guardrails = [
            "Do not use this report as an order instruction.",
            "Do not average down without a predefined invalidation level.",
        ]
        if risk_summary.market_mode == MarketMode.DEFENSE:
            guardrails.append("Do not add long exposure while defense rules are active.")
        if risk_summary.market_mode != MarketMode.DEFENSE:
            guardrails.append("Do not hold SOXS as a long-term position.")

        return ReportSection(
            section_id="trade_playbook",
            heading="Trade Playbook",
            facts=[f"Current market mode is {risk_summary.market_mode.value}."],
            inferences=[self._playbook_inference(risk_summary.market_mode)],
            uncertainties=["Execution timing still requires live market confirmation."],
            guardrails=guardrails,
        )

    def _playbook_inference(self, market_mode: MarketMode) -> str:
        if market_mode == MarketMode.DEFENSE:
            return "Prioritize capital protection and avoid new long exposure."
        if market_mode == MarketMode.OFFENSE:
            return "Small staged long entries are allowed if position rules remain clean."
        return "Stay selective and avoid forcing trades while signals are mixed."

    def _rule_status(self, risk_summary: RiskSummary, rule_id: str) -> RiskRuleStatus | None:
        for rule in risk_summary.rules:
            if rule.rule_id == rule_id:
                return rule.status
        return None
