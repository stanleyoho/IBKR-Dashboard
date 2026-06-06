from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.domain.marketdata.providers.fixture import FixtureMarketDataProvider
from app.domain.marketdata.refresh_service import MarketDataRefreshService
from app.domain.marketdata.snapshot_service import MarketDataSnapshotService
from app.domain.marketdata.sqlalchemy_repository import SQLAlchemyMarketDataRepository


def get_market_data_refresh_service(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> MarketDataRefreshService:
    return MarketDataRefreshService(
        SQLAlchemyMarketDataRepository(session),
        FixtureMarketDataProvider(),
    )


def get_market_data_snapshot_service(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> MarketDataSnapshotService:
    return MarketDataSnapshotService(SQLAlchemyMarketDataRepository(session))
