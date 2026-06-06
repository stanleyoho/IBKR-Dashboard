from app.brokers.errors import map_http_status_to_broker_error


def test_map_http_status_to_broker_error() -> None:
    auth_error = map_http_status_to_broker_error(401, "reauth required")
    missing_error = map_http_status_to_broker_error(404, "missing account")
    rate_limit_error = map_http_status_to_broker_error(429, "slow down")
    unavailable_error = map_http_status_to_broker_error(503, "gateway unavailable")
    unknown_error = map_http_status_to_broker_error(418, "unexpected")

    assert auth_error.code == "auth_required"
    assert auth_error.retryable is False
    assert str(missing_error) == "not_found: missing account"
    assert rate_limit_error.code == "rate_limited"
    assert rate_limit_error.retryable is True
    assert unavailable_error.code == "gateway_unavailable"
    assert unavailable_error.retryable is True
    assert unknown_error.code == "broker_error"
