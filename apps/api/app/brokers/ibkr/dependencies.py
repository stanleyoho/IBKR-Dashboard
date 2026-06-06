from app.brokers.ibkr.adapter import IBKRAdapter
from app.brokers.ibkr.client import IBKRGatewayClient
from app.brokers.types import BrokerAdapter
from app.core.config import get_settings


def get_ibkr_adapter() -> BrokerAdapter:
    settings = get_settings()
    return IBKRAdapter(IBKRGatewayClient(settings.ibkr_gateway_url))
