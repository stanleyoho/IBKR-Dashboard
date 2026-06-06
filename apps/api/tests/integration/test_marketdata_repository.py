import asyncio
import os
from datetime import UTC, date, datetime
from decimal import Decimal

import pytest
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.domain.marketdata.models import MarketBarRecord, WatchlistSymbolRecord
from app.domain.marketdata.sqlalchemy_repository import SQLAlchemyMarketDataRepository

pytestmark = pytest.mark.integration


def test_sqlalchemy_marketdata_repository_round_trips_bars() -> None:
    if os.getenv("RUN_DB_TESTS") != "true":
        pytest.skip("Set RUN_DB_TESTS=true to run PostgreSQL integration tests")

    async def run_test() -> None:
        engine = create_async_engine(os.environ["DATABASE_URL"])
        session_factory = async_sessionmaker(engine, expire_on_commit=False)
        provider_timestamp = datetime(2026, 6, 6, tzinfo=UTC)

        async with session_factory() as session:
            try:
                repository = SQLAlchemyMarketDataRepository(session)
                await repository.upsert_watchlist_symbol(
                    WatchlistSymbolRecord(
                        symbol="QQQ",
                        name="Invesco QQQ Trust",
                        asset_class="etf",
                        exchange="NASDAQ",
                        currency="USD",
                        tags=["core", "index"],
                    )
                )
                await repository.upsert_market_bars(
                    [
                        MarketBarRecord(
                            symbol="QQQ",
                            asset_class="etf",
                            timeframe="1d",
                            session="regular",
                            bar_date=date(2026, 6, 5),
                            open=Decimal("705.00"),
                            high=Decimal("712.20"),
                            low=Decimal("700.10"),
                            close=Decimal("707.10"),
                            volume=Decimal("51000000"),
                            vwap=Decimal("706.40"),
                            provider="fixture",
                            provider_timestamp=provider_timestamp,
                            is_adjusted=True,
                            raw_payload={"symbol": "QQQ"},
                        )
                    ]
                )

                symbols = await repository.list_watchlist_symbols()
                bars = await repository.list_latest_bars(["QQQ"], timeframe="1d")

                assert [symbol.symbol for symbol in symbols if symbol.symbol == "QQQ"] == ["QQQ"]
                assert len(bars) == 1
                assert bars[0].close == Decimal("707.10")
                assert bars[0].raw_payload == {"symbol": "QQQ"}
            finally:
                await session.execute(
                    delete(MarketBarRecord).where(MarketBarRecord.symbol == "QQQ")
                )
                await session.execute(
                    delete(WatchlistSymbolRecord).where(WatchlistSymbolRecord.symbol == "QQQ")
                )
                await session.commit()
                await engine.dispose()

    asyncio.run(run_test())
