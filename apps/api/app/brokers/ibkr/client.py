from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol, runtime_checkable

import httpx

from app.brokers.errors import BrokerError, map_http_status_to_broker_error
from app.brokers.ibkr.schemas import (
    IBKRAccountPayload,
    IBKRAuthStatusPayload,
    IBKRLedgerPayload,
    IBKRPositionPayload,
    parse_ibkr_payload,
)


@runtime_checkable
class IBKRClient(Protocol):
    async def get_auth_status(self) -> IBKRAuthStatusPayload: ...

    async def list_accounts(self) -> Sequence[IBKRAccountPayload]: ...

    async def get_ledger(self, account_id: str) -> IBKRLedgerPayload: ...

    async def list_positions(self, account_id: str) -> Sequence[IBKRPositionPayload]: ...


class IBKRGatewayClient:
    def __init__(self, base_url: str, timeout_seconds: float = 10.0) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout_seconds = timeout_seconds

    async def get_auth_status(self) -> IBKRAuthStatusPayload:
        payload = await self._get_json("/iserver/auth/status")
        return IBKRAuthStatusPayload.model_validate(payload)

    async def list_accounts(self) -> Sequence[IBKRAccountPayload]:
        payload = await self._get_json("/portfolio/accounts")
        accounts = payload.get("accounts", [])
        if not isinstance(accounts, list):
            raise BrokerError(code="broker_error", message="IBKR accounts payload is invalid")
        return [
            parse_ibkr_payload(IBKRAccountPayload, account)
            for account in accounts
            if isinstance(account, dict)
        ]

    async def get_ledger(self, account_id: str) -> IBKRLedgerPayload:
        payload = await self._get_json(f"/portfolio/{account_id}/ledger")
        return parse_ibkr_payload(IBKRLedgerPayload, payload)

    async def list_positions(self, account_id: str) -> Sequence[IBKRPositionPayload]:
        payload = await self._get_json(f"/portfolio/{account_id}/positions/0")
        positions = payload.get("positions", [])
        if not isinstance(positions, list):
            raise BrokerError(code="broker_error", message="IBKR positions payload is invalid")
        return [
            parse_ibkr_payload(IBKRPositionPayload, position)
            for position in positions
            if isinstance(position, dict)
        ]

    async def _get_json(self, path: str) -> dict[str, object]:
        url = f"{self._base_url}{path}"

        async with httpx.AsyncClient(verify=False, timeout=self._timeout_seconds) as client:
            try:
                response = await client.get(url)
                response.raise_for_status()
            except httpx.HTTPStatusError as error:
                raise map_http_status_to_broker_error(
                    error.response.status_code, error.response.text
                ) from error
            except httpx.HTTPError as error:
                raise BrokerError(
                    code="gateway_unavailable", message=str(error), retryable=True
                ) from error

        data = response.json()
        if not isinstance(data, dict):
            raise BrokerError(
                code="broker_error",
                message="IBKR Gateway returned a non-object auth status payload",
            )
        return data
