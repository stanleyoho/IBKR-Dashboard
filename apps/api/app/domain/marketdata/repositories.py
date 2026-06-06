from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol, runtime_checkable

from app.domain.marketdata.models import (
    MarketBarRecord,
    MarketDataJobRecord,
    TechnicalIndicatorRecord,
    WatchlistSymbolRecord,
)


@runtime_checkable
class MarketDataWatchlistRepository(Protocol):
    async def upsert_watchlist_symbol(
        self, symbol: WatchlistSymbolRecord
    ) -> WatchlistSymbolRecord: ...

    async def list_watchlist_symbols(self) -> Sequence[WatchlistSymbolRecord]: ...


@runtime_checkable
class MarketDataRefreshRepository(Protocol):
    async def upsert_market_bars(
        self, bars: Sequence[MarketBarRecord]
    ) -> Sequence[MarketBarRecord]: ...

    async def upsert_technical_indicators(
        self, indicators: Sequence[TechnicalIndicatorRecord]
    ) -> Sequence[TechnicalIndicatorRecord]: ...

    async def create_market_data_job(self, job: MarketDataJobRecord) -> MarketDataJobRecord: ...

    async def commit(self) -> None: ...

    async def rollback(self) -> None: ...


@runtime_checkable
class MarketDataSnapshotRepository(Protocol):
    async def list_watchlist_symbols(self) -> Sequence[WatchlistSymbolRecord]: ...

    async def list_latest_bars(
        self, symbols: Sequence[str], *, timeframe: str
    ) -> Sequence[MarketBarRecord]: ...

    async def list_latest_indicators(
        self, symbols: Sequence[str], *, timeframe: str
    ) -> Sequence[TechnicalIndicatorRecord]: ...
