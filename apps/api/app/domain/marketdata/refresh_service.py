from __future__ import annotations

from collections import defaultdict
from collections.abc import Sequence
from datetime import UTC, datetime, timedelta

from app.domain.marketdata.indicators import TechnicalIndicatorValue, compute_technical_indicators
from app.domain.marketdata.models import (
    MarketBarRecord,
    MarketDataJobRecord,
    TechnicalIndicatorRecord,
)
from app.domain.marketdata.providers.base import MarketDataProvider
from app.domain.marketdata.repositories import MarketDataRefreshRepository
from app.domain.marketdata.schemas import MarketBar, MarketDataRefreshResponse


class MarketDataRefreshService:
    def __init__(
        self, repository: MarketDataRefreshRepository, provider: MarketDataProvider
    ) -> None:
        self._repository = repository
        self._provider = provider

    async def refresh_market_data(
        self,
        *,
        symbols: Sequence[str],
        lookback_days: int,
        provider: str,
    ) -> MarketDataRefreshResponse:
        now = datetime.now(UTC)
        job = await self._repository.create_market_data_job(
            MarketDataJobRecord(
                provider=provider,
                status="running",
                symbol_count=len(symbols),
                bar_count=0,
                started_at=now,
                job_metadata={},
            )
        )

        try:
            normalized_symbols = [symbol.upper() for symbol in symbols]
            end_date = now.date()
            start_date = end_date - timedelta(days=lookback_days)
            bars = await self._provider.fetch_daily_bars(
                symbols=normalized_symbols,
                start_date=start_date,
                end_date=end_date,
            )
            bar_records = [self._to_bar_record(bar) for bar in bars]
            await self._repository.upsert_market_bars(bar_records)
            indicator_records = [
                self._to_indicator_record(indicator)
                for indicator in self._compute_indicators_by_symbol(bars)
            ]
            await self._repository.upsert_technical_indicators(indicator_records)

            finished_at = datetime.now(UTC)
            job.status = "success"
            job.bar_count = len(bar_records)
            job.finished_at = finished_at
            await self._repository.commit()

            return MarketDataRefreshResponse(
                job_id=str(job.id),
                status="success",
                symbol_count=len(normalized_symbols),
                bar_count=len(bar_records),
                finished_at=finished_at,
            )
        except Exception as error:
            await self._repository.rollback()
            failed_at = datetime.now(UTC)
            await self._repository.create_market_data_job(
                MarketDataJobRecord(
                    id=job.id,
                    provider=provider,
                    status="failed",
                    symbol_count=len(symbols),
                    bar_count=0,
                    started_at=now,
                    finished_at=failed_at,
                    error_message=str(error),
                    job_metadata={},
                )
            )
            await self._repository.commit()
            raise

    def _compute_indicators_by_symbol(
        self, bars: Sequence[MarketBar]
    ) -> Sequence[TechnicalIndicatorValue]:
        bars_by_symbol: dict[str, list[MarketBar]] = defaultdict(list)
        for bar in bars:
            bars_by_symbol[bar.symbol].append(bar)
        return [
            compute_technical_indicators(symbol_bars) for symbol_bars in bars_by_symbol.values()
        ]

    def _to_bar_record(self, bar: MarketBar) -> MarketBarRecord:
        return MarketBarRecord(
            symbol=bar.symbol,
            asset_class=bar.asset_class,
            timeframe=bar.timeframe,
            session=bar.session.value,
            bar_date=bar.bar_date,
            open=bar.open,
            high=bar.high,
            low=bar.low,
            close=bar.close,
            volume=bar.volume,
            vwap=bar.vwap,
            provider=bar.provider,
            provider_timestamp=bar.provider_timestamp,
            is_adjusted=bar.is_adjusted,
            raw_payload=bar.raw_payload,
        )

    def _to_indicator_record(self, indicator: TechnicalIndicatorValue) -> TechnicalIndicatorRecord:
        return TechnicalIndicatorRecord(
            symbol=indicator.symbol,
            asset_class=indicator.asset_class,
            timeframe=indicator.timeframe,
            bar_date=indicator.bar_date,
            ma5=indicator.ma5,
            ma10=indicator.ma10,
            ma20=indicator.ma20,
            ma60=indicator.ma60,
            atr14=indicator.atr14,
            source_bar_count=indicator.source_bar_count,
            computed_at=datetime.now(UTC),
        )
