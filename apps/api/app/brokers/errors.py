from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

BrokerErrorCode = Literal[
    "auth_required",
    "rate_limited",
    "not_found",
    "gateway_unavailable",
    "broker_error",
]


@dataclass(frozen=True)
class BrokerError(Exception):
    code: BrokerErrorCode
    message: str
    retryable: bool = False

    def __str__(self) -> str:
        return f"{self.code}: {self.message}"


def map_http_status_to_broker_error(status_code: int, message: str) -> BrokerError:
    if status_code in {401, 403}:
        return BrokerError(code="auth_required", message=message, retryable=False)
    if status_code == 404:
        return BrokerError(code="not_found", message=message, retryable=False)
    if status_code == 429:
        return BrokerError(code="rate_limited", message=message, retryable=True)
    if status_code in {502, 503, 504}:
        return BrokerError(code="gateway_unavailable", message=message, retryable=True)

    return BrokerError(code="broker_error", message=message, retryable=status_code >= 500)
