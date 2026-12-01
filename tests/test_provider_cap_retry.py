"""An exhausted provider allowance is a caller decision, not a transient retry."""
from __future__ import annotations

import httpx
import pytest

from mangrove_ai._transport._http import HttpTransport
from mangrove_ai.exceptions import RateLimitError


@pytest.mark.parametrize("method", ["GET", "HEAD", "OPTIONS", "PUT", "DELETE", "POST"])
def test_caller_limit_returns_immediately_without_sleep_or_resend(monkeypatch, method):
    requests = []
    sleeps = []
    monkeypatch.setattr("mangrove_ai._transport._retry.time.sleep", sleeps.append)

    def capped(request):
        requests.append(request)
        return httpx.Response(429, json={
            "error": "caller_limit_reached", "code": "CALLER_LIMIT_REACHED",
            "message": "The organization's daily X read limit is reached.",
            "retry_after": 43200, "correlation_id": "cap-fixture",
        })

    transport = HttpTransport(httpx_client=httpx.Client(transport=httpx.MockTransport(capped)))
    try:
        with pytest.raises(RateLimitError) as raised:
            transport.request(method, "https://api.example.invalid/api/v1/social/x-post-counts/ETH")
        assert raised.value.code == "CALLER_LIMIT_REACHED"
        assert raised.value.retry_after == 43200
        assert raised.value.correlation_id == "cap-fixture"
        assert len(requests) == 1
        assert sleeps == []
    finally:
        transport.close()


def test_transient_rate_limit_still_retries_and_honors_retry_after(monkeypatch):
    requests = []
    sleeps = []
    monkeypatch.setattr("mangrove_ai._transport._retry.time.sleep", sleeps.append)

    def throttled_once(request):
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(429, json={"code": "RATE_LIMITED", "retry_after": 2})
        return httpx.Response(200, json={"success": True})

    transport = HttpTransport(httpx_client=httpx.Client(transport=httpx.MockTransport(throttled_once)))
    try:
        assert transport.request("GET", "https://api.example.invalid/fixture").json() == {"success": True}
        assert len(requests) == 2
        assert sleeps == [2.0]
    finally:
        transport.close()
