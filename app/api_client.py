"""Клиент внешнего API курсов валют (зависимость requests)."""

from __future__ import annotations

from typing import Dict, Optional

import requests

DEFAULT_BASE_URL = "https://api.frankfurter.app"


class RateApiClient:
    """Получает курсы валют через HTTP API."""

    def __init__(
        self,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 10.0,
        session: Optional[requests.Session] = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = session or requests.Session()

    def get_rate(self, from_currency: str, to_currency: str) -> float:
        """Возвращает курс from_currency -> to_currency."""
        response = self.session.get(
            f"{self.base_url}/latest",
            params={"from": from_currency, "to": to_currency},
            timeout=self.timeout,
        )
        response.raise_for_status()
        data = response.json()
        rates = data.get("rates") or {}

        if to_currency not in rates:
            raise ValueError(
                f"Нет курса {from_currency} -> {to_currency}"
            )
        return float(rates[to_currency])

    def get_currencies(self) -> Dict[str, str]:
        """Возвращает словарь доступных валют."""
        response = self.session.get(
            f"{self.base_url}/currencies", timeout=self.timeout
        )
        response.raise_for_status()
        data = response.json()

        if not isinstance(data, dict):
            raise ValueError("API вернул неожиданный формат списка валют")
        return {str(code): str(name) for code, name in data.items()}
