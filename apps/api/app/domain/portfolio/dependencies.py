from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.brokers.ibkr.dependencies import get_ibkr_adapter
from app.brokers.types import BrokerAdapter
from app.db.session import get_session
from app.domain.portfolio.snapshot_service import PortfolioSnapshotService
from app.domain.portfolio.sqlalchemy_repository import SQLAlchemyPortfolioRepository
from app.domain.portfolio.sync_service import PortfolioSyncService


def get_portfolio_sync_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    adapter: Annotated[BrokerAdapter, Depends(get_ibkr_adapter)],
) -> PortfolioSyncService:
    return PortfolioSyncService(SQLAlchemyPortfolioRepository(session), adapter)


def get_portfolio_snapshot_service(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> PortfolioSnapshotService:
    return PortfolioSnapshotService(SQLAlchemyPortfolioRepository(session))
