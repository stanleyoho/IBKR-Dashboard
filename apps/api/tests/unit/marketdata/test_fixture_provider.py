import asyncio
from datetime import date
from decimal import Decimal

from app.domain.marketdata.providers.base import MarketDataProvider
from app.domain.marketdata.providers.fixture import FixtureMarketDataProvider


def test_fixture_provider_implements_market_data_contract() -> None:
    provider: MarketDataProvider = FixtureMarketDataProvider()

    bars = asyncio.run(
        provider.fetch_daily_bars(
            symbols=["QQQ", "SOXX"],
            start_date=date(2026, 6, 1),
            end_date=date(2026, 6, 5),
        )
    )

    assert provider.provider_id == "fixture"
    assert [bar.symbol for bar in bars] == ["QQQ", "QQQ", "SOXX", "SOXX"]
    assert bars[0].close == Decimal("700.00")
    assert bars[-1].provider == "fixture"
