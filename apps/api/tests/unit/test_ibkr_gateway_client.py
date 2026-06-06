import asyncio
from decimal import Decimal

import httpx

from app.brokers.errors import BrokerError
from app.brokers.ibkr.client import IBKRGatewayClient


def test_ibkr_gateway_client_fetches_auth_status(monkeypatch) -> None:
    requested_urls: list[str] = []

    async def mock_get(self, url: str):
        requested_urls.append(url)
        return httpx.Response(
            200,
            json={"authenticated": True, "connected": True, "unexpected": "ignored"},
            request=httpx.Request("GET", url),
        )

    monkeypatch.setattr(httpx.AsyncClient, "get", mock_get)

    async def run_client() -> None:
        client = IBKRGatewayClient("https://localhost:5000/v1/api/")
        status = await client.get_auth_status()

        assert requested_urls == ["https://localhost:5000/v1/api/iserver/auth/status"]
        assert status.authenticated is True
        assert status.connected is True

    asyncio.run(run_client())


def test_ibkr_gateway_client_maps_http_errors(monkeypatch) -> None:
    async def mock_get(self, url: str):
        return httpx.Response(
            503,
            text="gateway unavailable",
            request=httpx.Request("GET", url),
        )

    monkeypatch.setattr(httpx.AsyncClient, "get", mock_get)

    async def run_client() -> None:
        client = IBKRGatewayClient("https://localhost:5000/v1/api")

        try:
            await client.get_auth_status()
        except BrokerError as error:
            assert error.code == "gateway_unavailable"
            assert error.retryable is True
        else:
            raise AssertionError("Expected BrokerError")

    asyncio.run(run_client())


def test_ibkr_gateway_client_rejects_non_object_payload(monkeypatch) -> None:
    async def mock_get(self, url: str):
        return httpx.Response(
            200,
            json=["not", "an", "object"],
            request=httpx.Request("GET", url),
        )

    monkeypatch.setattr(httpx.AsyncClient, "get", mock_get)

    async def run_client() -> None:
        client = IBKRGatewayClient("https://localhost:5000/v1/api")

        try:
            await client.get_auth_status()
        except BrokerError as error:
            assert error.code == "broker_error"
            assert error.retryable is False
        else:
            raise AssertionError("Expected BrokerError")

    asyncio.run(run_client())


def test_ibkr_gateway_client_maps_transport_errors(monkeypatch) -> None:
    async def mock_get(self, url: str):
        raise httpx.ConnectError("connection refused", request=httpx.Request("GET", url))

    monkeypatch.setattr(httpx.AsyncClient, "get", mock_get)

    async def run_client() -> None:
        client = IBKRGatewayClient("https://localhost:5000/v1/api")

        try:
            await client.get_auth_status()
        except BrokerError as error:
            assert error.code == "gateway_unavailable"
            assert error.retryable is True
        else:
            raise AssertionError("Expected BrokerError")

    asyncio.run(run_client())


def test_ibkr_gateway_client_fetches_accounts_ledger_and_positions(monkeypatch) -> None:
    async def mock_get(self, url: str):
        if url.endswith("/portfolio/accounts"):
            payload = {
                "accounts": [
                    {
                        "accountId": "DU123456",
                        "displayName": "Demo",
                        "baseCurrency": "USD",
                    }
                ]
            }
        elif url.endswith("/portfolio/DU123456/ledger"):
            payload = {
                "accountId": "DU123456",
                "netLiquidation": "2500.00",
                "cash": "1000.00",
                "buyingPower": "5000.00",
                "currency": "USD",
                "updatedAt": "2026-06-06T00:00:00Z",
            }
        elif url.endswith("/portfolio/DU123456/positions/0"):
            payload = {
                "positions": [
                    {
                        "accountId": "DU123456",
                        "symbol": "AAPL",
                        "assetClass": "stock",
                        "quantity": "10",
                        "marketValue": "1800.50",
                        "averageCost": "170.00",
                        "costBasis": "1700.00",
                        "unrealizedPnl": "100.50",
                        "currency": "USD",
                        "updatedAt": "2026-06-06T00:00:00Z",
                    }
                ]
            }
        else:
            raise AssertionError(f"Unexpected URL: {url}")

        return httpx.Response(
            200,
            json=payload,
            request=httpx.Request("GET", url),
        )

    monkeypatch.setattr(httpx.AsyncClient, "get", mock_get)

    async def run_client() -> None:
        client = IBKRGatewayClient("https://localhost:5000/v1/api")

        accounts = await client.list_accounts()
        ledger = await client.get_ledger("DU123456")
        positions = await client.list_positions("DU123456")

        assert accounts[0].account_id == "DU123456"
        assert ledger.net_liquidation == Decimal("2500.00")
        assert positions[0].symbol == "AAPL"

    asyncio.run(run_client())
