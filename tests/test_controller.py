"""Тесты контроллера."""

import requests

from app.controller import AppController
from app.models import Conversion


class FakeService:
    def __init__(self):
        self.items = []
        self.error = None
        self.currencies_error = None
        self.cleared = False

    def convert(self, amount, from_currency, to_currency):
        if self.error:
            raise self.error
        conversion = Conversion(
            amount=amount,
            from_currency=from_currency.upper(),
            to_currency=to_currency.upper(),
            rate=1.0,
            result=amount,
        )
        self.items.append(conversion)
        return conversion

    def history(self, limit=None):
        if self.error:
            raise self.error
        if limit is None:
            return list(self.items)
        return list(self.items[-limit:])

    def clear_history(self):
        self.cleared = True
        self.items.clear()

    def currencies(self):
        if self.currencies_error:
            raise self.currencies_error
        return {"USD": "US Dollar"}


class FakeView:
    def __init__(self):
        self.events = []
        self.errors = []

    def show_conversion(self, conversion):
        self.events.append(("conversion", conversion))

    def show_history(self, items):
        self.events.append(("history", items))

    def show_currencies(self, currencies):
        self.events.append(("currencies", currencies))

    def show_error(self, message):
        self.errors.append(message)

    def show_message(self, message):
        self.events.append(("message", message))


def test_convert_success():
    service = FakeService()
    view = FakeView()
    controller = AppController(service, view)

    assert controller.convert(10, "usd", "eur") == 0
    assert view.events[0][0] == "conversion"
    assert view.errors == []


def test_convert_value_error():
    service = FakeService()
    service.error = ValueError("плохая сумма")
    view = FakeView()
    controller = AppController(service, view)

    assert controller.convert(10, "usd", "eur") == 1
    assert view.errors == ["плохая сумма"]


def test_convert_request_error():
    service = FakeService()
    service.error = requests.ConnectionError("нет сети")
    view = FakeView()
    controller = AppController(service, view)

    assert controller.convert(10, "usd", "eur") == 1
    assert "нет сети" in view.errors[0]


def test_history():
    service = FakeService()
    service.items.append(Conversion(10, "USD", "EUR", 1.0, 10))
    view = FakeView()
    controller = AppController(service, view)

    assert controller.history(5) == 0
    assert view.events[0][0] == "history"


def test_clear():
    service = FakeService()
    service.items.append(Conversion(10, "USD", "EUR", 1.0, 10))
    view = FakeView()
    controller = AppController(service, view)

    assert controller.clear() == 0
    assert service.cleared is True
    assert view.events[0][0] == "message"


def test_currencies():
    service = FakeService()
    view = FakeView()
    controller = AppController(service, view)

    assert controller.currencies() == 0
    assert view.events[0][0] == "currencies"


def test_currencies_error():
    service = FakeService()
    service.currencies_error = ValueError("нет данных")
    view = FakeView()
    controller = AppController(service, view)

    assert controller.currencies() == 1
    assert view.errors == ["нет данных"]
