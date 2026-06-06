from __future__ import annotations

from collections.abc import Sequence
from typing import Literal, cast

from app.domain.marketdata.models import (
    MarketBarRecord,
    TechnicalIndicatorRecord,
    WatchlistSymbolRecord,
)
from app.domain.marketdata.repositories import MarketDataSnapshotRepository
from app.domain.marketdata.schemas import MarketSnapshot, WatchlistSymbol


class MarketDataSnapshotService:
    def __init__(self, repository: MarketDataSnapshotRepository) -> None:
        self._repository = repository

    async def get_watchlist(self) -> list[WatchlistSymbol]:
        records = await self._repository.list_watchlist_symbols()
        return [self._to_watchlist_symbol(record) for record in records]

    async def get_snapshots(self, symbols: Sequence[str]) -> list[MarketSnapshot]:
        normalized_symbols = [symbol.upper() for symbol in symbols]
        bars = await self._repository.list_latest_bars(normalized_symbols, timeframe="1d")
        indicators = await self._repository.list_latest_indicators(
            normalized_symbols, timeframe="1d"
        )
        bars_by_symbol = {bar.symbol: bar for bar in bars}
        indicators_by_symbol = {indicator.symbol: indicator for indicator in indicators}

        return [
            self._to_snapshot(symbol, bars_by_symbol.get(symbol), indicators_by_symbol.get(symbol))
            for symbol in normalized_symbols
        ]

    def _to_watchlist_symbol(self, record: WatchlistSymbolRecord) -> WatchlistSymbol:
        return WatchlistSymbol(
            symbol=record.symbol,
            name=record.name,
            asset_class=record.asset_class,
            exchange=record.exchange,
            currency=record.currency,
            tags=list(record.tags),
        )

    def _to_snapshot(
        self,
        symbol: str,
        bar: MarketBarRecord | None,
        indicator: TechnicalIndicatorRecord | None,
    ) -> MarketSnapshot:
        if bar is None:
            return MarketSnapshot(
                symbol=symbol,
                asset_class="unknown",
                freshness="missing_data",
            )

        return MarketSnapshot(
            symbol=symbol,
            asset_class=bar.asset_class,
            last_close=bar.close,
            bar_date=bar.bar_date,
            ma5=indicator.ma5 if indicator is not None else None,
            ma10=indicator.ma10 if indicator is not None else None,
            ma20=indicator.ma20 if indicator is not None else None,
            ma60=indicator.ma60 if indicator is not None else None,
            atr14=indicator.atr14 if indicator is not None else None,
            provider=bar.provider,
            freshness=cast(
                Literal["regular", "pre_market", "after_hours", "delayed", "missing_data"],
                bar.session,
            ),
            computed_at=indicator.computed_at if indicator is not None else None,
        )
