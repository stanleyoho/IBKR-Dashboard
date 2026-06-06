from __future__ import annotations

from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, Field


class ReportType(StrEnum):
    DAILY = "daily"


class ReportSection(BaseModel):
    section_id: str
    heading: str
    facts: list[str] = Field(default_factory=list)
    inferences: list[str] = Field(default_factory=list)
    uncertainties: list[str] = Field(default_factory=list)
    guardrails: list[str] = Field(default_factory=list)


class DailyReportRequest(BaseModel):
    portfolio_note: str | None = None
    macro_notes: list[str] = Field(default_factory=list)
    watchlist: list[str] = Field(default_factory=list)


class DailyReportResponse(BaseModel):
    report_type: ReportType
    title: str
    sections: list[ReportSection] = Field(default_factory=list)
    generated_at: datetime
    disclaimer: str
