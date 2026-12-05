"""Контроллер: связывает слой сервисов и представление."""

from __future__ import annotations

import requests

from app.service import CurrencyService
from app.view import ConsoleView


class AppController:
    """Обрабатывает команды приложения."""

    def __init__(self, service: CurrencyService, view: ConsoleView) -> None:
        self.service = service
        self.view = view

    def convert(
        self, amount: float, from_currency: str, to_currency: str
    ) -> int:
        """Конвертирует сумму; возвращает код завершения."""
        try:
            conversion = self.service.convert(
                amount, from_currency, to_currency
            )
        except (ValueError, requests.RequestException) as error:
            self.view.show_error(str(error))
            return 1

        self.view.show_conversion(conversion)
        return 0

    def history(self, limit: int = 10) -> int:
        """Показывает историю; возвращает код завершения."""
        try:
            items = self.service.history(limit)
        except ValueError as error:
            self.view.show_error(str(error))
            return 1

        self.view.show_history(items)
        return 0

    def currencies(self) -> int:
        """Показывает доступные валюты; возвращает код завершения."""
        try:
            currencies = self.service.currencies()
        except (ValueError, requests.RequestException) as error:
            self.view.show_error(str(error))
            return 1

        self.view.show_currencies(currencies)
        return 0

    def clear(self) -> int:
        """Очищает историю; возвращает код завершения."""
        self.service.clear_history()
        self.view.show_message("История очищена.")
        return 0
