"""Тесты сервисного слоя."""

import pytest

from app.service import CurrencyService


class FakeApiClient:
    def __init__(self, rate=0.9):
        self.rate = rate
        self.rate_calls = []

    def get_rate(self, from_currency, to_currency):
        self.rate_calls.append((from_currency, to_currency))
        return self.rate

    def get_currencies(self):
        return {"USD": "US Dollar", "EUR": "Euro"}


class FakeRepository:
    def __init__(self):
        self.items = []

    def add(self, conversion):
        self.items.append(conversion)

    def list(self, limit=None):
        if limit is None:
            return list(self.items)
        if limit == 0:
            return []
        return list(self.items[-limit:])

    def clear(self):
        self.items.clear()


def test_convert_computes_and_saves():
    api = FakeApiClient(rate=0.9)
    repository = FakeRepository()
    service = CurrencyService(api, repository)

    conversion = service.convert(100, "usd", "eur")

    assert conversion.from_currency == "USD"
    assert conversion.to_currency == "EUR"
    assert conversion.rate == 0.9
    assert conversion.result == 90.0
    assert repository.items == [conversion]
    assert api.rate_calls == [("USD", "EUR")]


def test_convert_same_currency_uses_rate_one():
    api = FakeApiClient()
    service = CurrencyService(api, FakeRepository())

    conversion = service.convert(50, "EUR", "eur")

    assert conversion.rate == 1.0
    assert conversion.result == 50.0
    assert api.rate_calls == []


def test_convert_invalid_amount():
    service = CurrencyService(FakeApiClient(), FakeRepository())
    with pytest.raises(ValueError):
        service.convert(0, "USD", "EUR")


def test_convert_empty_currency():
    service = CurrencyService(FakeApiClient(), FakeRepository())
    with pytest.raises(ValueError):
        service.convert(10, "  ", "EUR")


def test_history_and_clear():
    service = CurrencyService(FakeApiClient(), FakeRepository())
    service.convert(10, "USD", "EUR")
    service.convert(20, "USD", "EUR")

    assert len(service.history()) == 2
    assert len(service.history(1)) == 1

    service.clear_history()
    assert service.history() == []


def test_currencies_delegates_to_api():
    service = CurrencyService(FakeApiClient(), FakeRepository())
    assert "USD" in service.currencies()
