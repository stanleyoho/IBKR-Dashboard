from __future__ import annotations

from collections.abc import Sequence
from datetime import UTC, date, datetime
from decimal import Decimal
from typing import ClassVar

from app.domain.marketdata.schemas import MarketBar, MarketSession


class FixtureMarketDataProvider:
    provider_id: ClassVar[str] = "fixture"

    async def fetch_daily_bars(
        self,
        *,
        symbols: Sequence[str],
        start_date: date,
        end_date: date,
    ) -> Sequence[MarketBar]:
        bars: list[MarketBar] = []
        for symbol in symbols:
            normalized_symbol = symbol.upper()
            bars.extend(
                bar
                for bar in self._bars_for_symbol(normalized_symbol)
                if start_date <= bar.bar_date <= end_date
            )
        return bars

    def _bars_for_symbol(self, symbol: str) -> Sequence[MarketBar]:
        if symbol == "QQQ":
            return [
                self._bar("QQQ", date(2026, 6, 1), "700.00"),
                self._bar("QQQ", date(2026, 6, 5), "707.10"),
            ]
        if symbol == "SOXX":
            return [
                self._bar("SOXX", date(2026, 6, 1), "540.00"),
                self._bar("SOXX", date(2026, 6, 5), "542.25"),
            ]
        return []

    def _bar(self, symbol: str, bar_date: date, close: str) -> MarketBar:
        close_value = Decimal(close)
        return MarketBar(
            symbol=symbol,
            asset_class="etf",
            timeframe="1d",
            session=MarketSession.DELAYED,
            bar_date=bar_date,
            open=close_value - Decimal("1.00"),
            high=close_value + Decimal("2.00"),
            low=close_value - Decimal("2.00"),
            close=close_value,
            volume=Decimal("1000000"),
            vwap=close_value,
            provider=self.provider_id,
            provider_timestamp=datetime(2026, 6, 6, tzinfo=UTC),
            is_adjusted=True,
            raw_payload={"symbol": symbol, "close": close},
        )
