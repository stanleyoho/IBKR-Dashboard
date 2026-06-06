from datetime import UTC, datetime

from fastapi.testclient import TestClient

from app.brokers.errors import BrokerError
from app.brokers.ibkr.dependencies import get_ibkr_adapter
from app.brokers.types import BrokerAuthStatus
from app.main import create_app


class MockAuthAdapter:
    broker_id = "ibkr"

    def __init__(
        self,
        *,
        authenticated: bool,
        connected: bool,
        competing: bool = False,
    ) -> None:
        self._authenticated = authenticated
        self._connected = connected
        self._competing = competing

    async def get_auth_status(self) -> BrokerAuthStatus:
        if self._competing:
            status = "degraded"
        elif self._authenticated and self._connected:
            status = "authenticated"
        elif self._connected:
            status = "reauth_required"
        else:
            status = "disconnected"

        return BrokerAuthStatus(
            broker="ibkr",
            status=status,
            connected=self._connected,
            authenticated=self._authenticated,
            competing=self._competing,
            checked_at=datetime(2026, 6, 6, tzinfo=UTC),
        )


class FailingAuthAdapter:
    broker_id = "ibkr"

    async def get_auth_status(self) -> BrokerAuthStatus:
        raise BrokerError(code="gateway_unavailable", message="Gateway down", retryable=True)


def create_test_client(adapter: object) -> TestClient:
    app = create_app()
    app.dependency_overrides[get_ibkr_adapter] = lambda: adapter
    return TestClient(app)


def test_ibkr_auth_status_returns_authenticated() -> None:
    client = create_test_client(MockAuthAdapter(authenticated=True, connected=True))

    response = client.get("/api/brokers/ibkr/auth-status")

    assert response.status_code == 200
    assert response.json() == {
        "broker": "ibkr",
        "status": "authenticated",
        "connected": True,
        "authenticated": True,
        "competing": False,
        "checked_at": "2026-06-06T00:00:00+00:00",
        "message": None,
    }


def test_ibkr_auth_status_returns_reauth_required() -> None:
    client = create_test_client(MockAuthAdapter(authenticated=False, connected=True))

    response = client.get("/api/brokers/ibkr/auth-status")

    assert response.status_code == 200
    assert response.json()["status"] == "reauth_required"


def test_ibkr_auth_status_returns_disconnected() -> None:
    client = create_test_client(MockAuthAdapter(authenticated=False, connected=False))

    response = client.get("/api/brokers/ibkr/auth-status")

    assert response.status_code == 200
    assert response.json()["status"] == "disconnected"


def test_ibkr_auth_status_maps_broker_error() -> None:
    app = create_app()
    app.dependency_overrides[get_ibkr_adapter] = lambda: FailingAuthAdapter()
    client = TestClient(app)

    response = client.get("/api/brokers/ibkr/auth-status")

    assert response.status_code == 503
    assert response.json()["detail"] == {
        "code": "gateway_unavailable",
        "message": "Gateway down",
        "retryable": True,
    }
