from __future__ import annotations

from collections.abc import Sequence
from datetime import date
from typing import ClassVar, Protocol, runtime_checkable

from app.domain.marketdata.schemas import MarketBar


@runtime_checkable
class MarketDataProvider(Protocol):
    provider_id: ClassVar[str]

    async def fetch_daily_bars(
        self,
        *,
        symbols: Sequence[str],
        start_date: date,
        end_date: date,
    ) -> Sequence[MarketBar]: ...
