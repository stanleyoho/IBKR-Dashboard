from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.marketdata.models import (
    MarketBarRecord,
    MarketDataJobRecord,
    TechnicalIndicatorRecord,
    WatchlistSymbolRecord,
)


class SQLAlchemyMarketDataRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def upsert_watchlist_symbol(self, symbol: WatchlistSymbolRecord) -> WatchlistSymbolRecord:
        existing = await self._scalar(
            select(WatchlistSymbolRecord).where(
                WatchlistSymbolRecord.symbol == symbol.symbol,
                WatchlistSymbolRecord.asset_class == symbol.asset_class,
            )
        )
        if existing is None:
            self._session.add(symbol)
            await self._session.flush()
            return symbol

        existing.name = symbol.name
        existing.exchange = symbol.exchange
        existing.currency = symbol.currency
        existing.is_active = symbol.is_active
        existing.tags = symbol.tags
        await self._session.flush()
        return existing

    async def list_watchlist_symbols(self) -> Sequence[WatchlistSymbolRecord]:
        result = await self._session.scalars(
            select(WatchlistSymbolRecord)
            .where(WatchlistSymbolRecord.is_active.is_(True))
            .order_by(WatchlistSymbolRecord.symbol)
        )
        return result.all()

    async def upsert_market_bars(
        self, bars: Sequence[MarketBarRecord]
    ) -> Sequence[MarketBarRecord]:
        saved: list[MarketBarRecord] = []
        for bar in bars:
            saved.append(await self._upsert_market_bar(bar))
        return saved

    async def list_latest_bars(
        self, symbols: Sequence[str], *, timeframe: str
    ) -> Sequence[MarketBarRecord]:
        normalized_symbols = [symbol.upper() for symbol in symbols]
        result = await self._session.scalars(
            select(MarketBarRecord)
            .where(
                MarketBarRecord.symbol.in_(normalized_symbols),
                MarketBarRecord.timeframe == timeframe,
            )
            .order_by(MarketBarRecord.symbol, MarketBarRecord.bar_date.desc())
        )
        rows = result.all()
        latest_by_symbol: dict[str, MarketBarRecord] = {}
        for row in rows:
            latest_by_symbol.setdefault(row.symbol, row)
        return list(latest_by_symbol.values())

    async def upsert_technical_indicators(
        self, indicators: Sequence[TechnicalIndicatorRecord]
    ) -> Sequence[TechnicalIndicatorRecord]:
        saved: list[TechnicalIndicatorRecord] = []
        for indicator in indicators:
            saved.append(await self._upsert_technical_indicator(indicator))
        return saved

    async def list_latest_indicators(
        self, symbols: Sequence[str], *, timeframe: str
    ) -> Sequence[TechnicalIndicatorRecord]:
        normalized_symbols = [symbol.upper() for symbol in symbols]
        result = await self._session.scalars(
            select(TechnicalIndicatorRecord)
            .where(
                TechnicalIndicatorRecord.symbol.in_(normalized_symbols),
                TechnicalIndicatorRecord.timeframe == timeframe,
            )
            .order_by(TechnicalIndicatorRecord.symbol, TechnicalIndicatorRecord.bar_date.desc())
        )
        rows = result.all()
        latest_by_symbol: dict[str, TechnicalIndicatorRecord] = {}
        for row in rows:
            latest_by_symbol.setdefault(row.symbol, row)
        return list(latest_by_symbol.values())

    async def create_market_data_job(self, job: MarketDataJobRecord) -> MarketDataJobRecord:
        self._session.add(job)
        await self._session.flush()
        return job

    async def commit(self) -> None:
        await self._session.commit()

    async def rollback(self) -> None:
        await self._session.rollback()

    async def _upsert_market_bar(self, bar: MarketBarRecord) -> MarketBarRecord:
        existing = await self._scalar(
            select(MarketBarRecord).where(
                MarketBarRecord.symbol == bar.symbol,
                MarketBarRecord.asset_class == bar.asset_class,
                MarketBarRecord.timeframe == bar.timeframe,
                MarketBarRecord.session == bar.session,
                MarketBarRecord.bar_date == bar.bar_date,
                MarketBarRecord.provider == bar.provider,
            )
        )
        if existing is None:
            self._session.add(bar)
            await self._session.flush()
            return bar

        existing.open = bar.open
        existing.high = bar.high
        existing.low = bar.low
        existing.close = bar.close
        existing.volume = bar.volume
        existing.vwap = bar.vwap
        existing.provider_timestamp = bar.provider_timestamp
        existing.is_adjusted = bar.is_adjusted
        existing.raw_payload = bar.raw_payload
        await self._session.flush()
        return existing

    async def _upsert_technical_indicator(
        self, indicator: TechnicalIndicatorRecord
    ) -> TechnicalIndicatorRecord:
        existing = await self._scalar(
            select(TechnicalIndicatorRecord).where(
                TechnicalIndicatorRecord.symbol == indicator.symbol,
                TechnicalIndicatorRecord.asset_class == indicator.asset_class,
                TechnicalIndicatorRecord.timeframe == indicator.timeframe,
                TechnicalIndicatorRecord.bar_date == indicator.bar_date,
            )
        )
        if existing is None:
            self._session.add(indicator)
            await self._session.flush()
            return indicator

        existing.ma5 = indicator.ma5
        existing.ma10 = indicator.ma10
        existing.ma20 = indicator.ma20
        existing.ma60 = indicator.ma60
        existing.atr14 = indicator.atr14
        existing.source_bar_count = indicator.source_bar_count
        existing.computed_at = indicator.computed_at
        await self._session.flush()
        return existing

    async def _scalar[T](self, statement: Select[tuple[T]]) -> T | None:
        return await self._session.scalar(statement)
