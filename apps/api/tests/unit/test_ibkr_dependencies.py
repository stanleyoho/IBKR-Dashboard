from app.brokers.ibkr.adapter import IBKRAdapter
from app.brokers.ibkr.dependencies import get_ibkr_adapter
from app.brokers.types import BrokerAdapter
from app.core.config import get_settings


def test_get_ibkr_adapter_builds_gateway_backed_adapter(monkeypatch) -> None:
    monkeypatch.setenv("IBKR_GATEWAY_URL", "https://localhost:5000/v1/api/")
    get_settings.cache_clear()

    try:
        adapter = get_ibkr_adapter()
    finally:
        get_settings.cache_clear()

    assert isinstance(adapter, IBKRAdapter)
    assert isinstance(adapter, BrokerAdapter)
