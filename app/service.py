"""Слой сервисов: бизнес-логика конвертации."""

from __future__ import annotations

from typing import Dict, List, Optional

from app.api_client import RateApiClient
from app.models import Conversion
from app.repository import ConversionRepository


class CurrencyService:
    """Связывает API курсов и репозиторий истории."""

    def __init__(
        self,
        api_client: RateApiClient,
        repository: ConversionRepository,
    ) -> None:
        self.api_client = api_client
        self.repository = repository

    def convert(
        self,
        amount: float,
        from_currency: str,
        to_currency: str,
    ) -> Conversion:
        """Конвертирует сумму и сохраняет операцию в историю."""
        if amount <= 0:
            raise ValueError("Сумма должна быть больше нуля")

        from_code = from_currency.strip().upper()
        to_code = to_currency.strip().upper()
        if not from_code or not to_code:
            raise ValueError("Коды валют не могут быть пустыми")

        if from_code == to_code:
            rate = 1.0
        else:
            rate = self.api_client.get_rate(from_code, to_code)

        conversion = Conversion(
            amount=round(float(amount), 2),
            from_currency=from_code,
            to_currency=to_code,
            rate=round(float(rate), 6),
            result=round(float(amount) * float(rate), 2),
        )
        self.repository.add(conversion)
        return conversion

    def history(self, limit: Optional[int] = None) -> List[Conversion]:
        """Возвращает историю конвертаций."""
        return self.repository.list(limit)

    def clear_history(self) -> None:
        """Очищает историю конвертаций."""
        self.repository.clear()

    def currencies(self) -> Dict[str, str]:
        """Возвращает доступные валюты из API."""
        return self.api_client.get_currencies()
