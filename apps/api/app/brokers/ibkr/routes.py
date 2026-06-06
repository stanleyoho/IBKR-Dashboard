from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.brokers.errors import BrokerError
from app.brokers.ibkr.dependencies import get_ibkr_adapter
from app.brokers.types import BrokerAdapter

router = APIRouter(prefix="/api/brokers/ibkr", tags=["ibkr"])


@router.get("/auth-status")
async def get_auth_status(adapter: Annotated[BrokerAdapter, Depends(get_ibkr_adapter)]):
    try:
        return await adapter.get_auth_status()
    except BrokerError as error:
        status_code = 503 if error.retryable else 502
        raise HTTPException(
            status_code=status_code,
            detail={"code": error.code, "message": error.message, "retryable": error.retryable},
        ) from error
