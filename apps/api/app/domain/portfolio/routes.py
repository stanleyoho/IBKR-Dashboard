from typing import Annotated

from fastapi import APIRouter, Depends

from app.domain.portfolio.dependencies import (
    get_portfolio_snapshot_service,
    get_portfolio_sync_service,
)
from app.domain.portfolio.schemas import (
    PortfolioRefreshRequest,
    PortfolioRefreshResponse,
    PortfolioSnapshotRead,
)
from app.domain.portfolio.snapshot_service import PortfolioSnapshotService
from app.domain.portfolio.sync_service import PortfolioSyncService

router = APIRouter(prefix="/api/portfolio", tags=["portfolio"])


@router.post("/refresh", response_model=PortfolioRefreshResponse)
async def refresh_portfolio(
    request: PortfolioRefreshRequest,
    sync_service: Annotated[PortfolioSyncService, Depends(get_portfolio_sync_service)],
) -> PortfolioRefreshResponse:
    return await sync_service.refresh_portfolio(trigger_source="manual")


@router.get("/snapshot", response_model=PortfolioSnapshotRead)
async def get_portfolio_snapshot(
    snapshot_service: Annotated[
        PortfolioSnapshotService,
        Depends(get_portfolio_snapshot_service),
    ],
) -> PortfolioSnapshotRead:
    return await snapshot_service.get_snapshot()
