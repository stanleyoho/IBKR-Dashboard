from collections.abc import Sequence
from datetime import date
from typing import ClassVar

import pytest

from app.domain.marketdata.models import (
    MarketBarRecord,
    MarketDataJobRecord,
    TechnicalIndicatorRecord,
    WatchlistSymbolRecord,
)
from app.domain.marketdata.providers.fixture import FixtureMarketDataProvider
from app.domain.marketdata.refresh_service import MarketDataRefreshService
from app.domain.marketdata.schemas import MarketBar


@pytest.mark.anyio
async def test_refresh_service_persists_bars_and_indicators() -> None:
    repository = FakeMarketDataRepository()
    service = MarketDataRefreshService(repository, FixtureMarketDataProvider())

    response = await service.refresh_market_data(
        symbols=["QQQ", "SOXX"],
        lookback_days=30,
        provider="fixture",
    )

    assert response.status == "success"
    assert response.symbol_count == 2
    assert response.bar_count == 4
    assert repository.committed is True
    assert len(repository.market_bars) == 4
    assert len(repository.indicators) == 2


@pytest.mark.anyio
async def test_refresh_service_records_failed_job_when_provider_fails() -> None:
    repository = FakeMarketDataRepository()
    service = MarketDataRefreshService(repository, FailingProvider())

    with pytest.raises(RuntimeError, match="provider unavailable"):
        await service.refresh_market_data(symbols=["QQQ"], lookback_days=30, provider="fixture")

    assert repository.rolled_back is True
    assert repository.jobs[-1].status == "failed"
    assert repository.jobs[-1].error_message == "provider unavailable"


class FakeMarketDataRepository:
    def __init__(self) -> None:
        self.jobs: list[MarketDataJobRecord] = []
        self.market_bars: list[MarketBarRecord] = []
        self.indicators: list[TechnicalIndicatorRecord] = []
        self.committed = False
        self.rolled_back = False

    async def upsert_watchlist_symbol(self, symbol: WatchlistSymbolRecord) -> WatchlistSymbolRecord:
        return symbol

    async def list_watchlist_symbols(self) -> Sequence[WatchlistSymbolRecord]:
        return []

    async def create_market_data_job(self, job: MarketDataJobRecord) -> MarketDataJobRecord:
        self.jobs.append(job)
        return job

    async def upsert_market_bars(
        self, bars: Sequence[MarketBarRecord]
    ) -> Sequence[MarketBarRecord]:
        self.market_bars.extend(list(bars))
        return bars

    async def upsert_technical_indicators(
        self, indicators: Sequence[TechnicalIndicatorRecord]
    ) -> Sequence[TechnicalIndicatorRecord]:
        self.indicators.extend(list(indicators))
        return indicators

    async def commit(self) -> None:
        self.committed = True

    async def rollback(self) -> None:
        self.rolled_back = True


class FailingProvider:
    provider_id: ClassVar[str] = "fixture"

    async def fetch_daily_bars(
        self,
        *,
        symbols: Sequence[str],
        start_date: date,
        end_date: date,
    ) -> Sequence[MarketBar]:
        raise RuntimeError("provider unavailable")
