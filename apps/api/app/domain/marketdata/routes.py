from typing import Annotated

from fastapi import APIRouter, Depends

from app.domain.marketdata.dependencies import (
    get_market_data_refresh_service,
    get_market_data_snapshot_service,
)
from app.domain.marketdata.refresh_service import MarketDataRefreshService
from app.domain.marketdata.schemas import (
    MarketDataRefreshRequest,
    MarketDataRefreshResponse,
    MarketSnapshotResponse,
    WatchlistResponse,
)
from app.domain.marketdata.snapshot_service import MarketDataSnapshotService

router = APIRouter(prefix="/api/market", tags=["market"])


@router.post("/refresh", response_model=MarketDataRefreshResponse)
async def refresh_market_data(
    request: MarketDataRefreshRequest,
    refresh_service: Annotated[
        MarketDataRefreshService,
        Depends(get_market_data_refresh_service),
    ],
) -> MarketDataRefreshResponse:
    return await refresh_service.refresh_market_data(
        symbols=request.symbols,
        lookback_days=request.lookback_days,
        provider=request.provider,
    )


@router.get("/watchlist", response_model=WatchlistResponse)
async def get_market_watchlist(
    snapshot_service: Annotated[
        MarketDataSnapshotService,
        Depends(get_market_data_snapshot_service),
    ],
) -> WatchlistResponse:
    return WatchlistResponse(symbols=await snapshot_service.get_watchlist())


@router.get("/snapshot", response_model=MarketSnapshotResponse)
async def get_market_snapshot(
    symbols: str,
    snapshot_service: Annotated[
        MarketDataSnapshotService,
        Depends(get_market_data_snapshot_service),
    ],
) -> MarketSnapshotResponse:
    requested_symbols = [symbol.strip() for symbol in symbols.split(",") if symbol.strip()]
    return MarketSnapshotResponse(snapshots=await snapshot_service.get_snapshots(requested_symbols))
