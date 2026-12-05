"""Тесты клиента API (зависимость requests)."""

import pytest
import requests

from app.api_client import RateApiClient


class FakeResponse:
    def __init__(self, payload, status_ok=True):
        self.payload = payload
        self.status_ok = status_ok

    def raise_for_status(self):
        if not self.status_ok:
            raise requests.HTTPError("HTTP error")

    def json(self):
        return self.payload


class FakeSession:
    def __init__(self, payload, status_ok=True):
        self.payload = payload
        self.status_ok = status_ok
        self.calls = []

    def get(self, url, params=None, timeout=None):
        self.calls.append((url, params, timeout))
        return FakeResponse(self.payload, self.status_ok)


def test_get_rate_parses_response():
    session = FakeSession({"base": "USD", "rates": {"EUR": 0.91}})
    client = RateApiClient(session=session)

    assert client.get_rate("USD", "EUR") == 0.91
    assert session.calls[0][1] == {"from": "USD", "to": "EUR"}


def test_get_rate_unknown_currency_raises():
    client = RateApiClient(session=FakeSession({"rates": {}}))
    with pytest.raises(ValueError):
        client.get_rate("USD", "XYZ")


def test_get_rate_http_error_raises():
    client = RateApiClient(session=FakeSession({}, status_ok=False))
    with pytest.raises(requests.HTTPError):
        client.get_rate("USD", "EUR")


def test_get_currencies_parses_dict():
    session = FakeSession({"USD": "US Dollar", "EUR": "Euro"})
    client = RateApiClient(session=session)

    assert client.get_currencies() == {
        "USD": "US Dollar",
        "EUR": "Euro",
    }


def test_get_currencies_rejects_non_dict():
    client = RateApiClient(session=FakeSession(["USD"]))
    with pytest.raises(ValueError):
        client.get_currencies()
