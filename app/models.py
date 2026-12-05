"""Доменные модели приложения."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass(frozen=True)
class Conversion:
    """Результат конвертации валюты."""

    amount: float
    from_currency: str
    to_currency: str
    rate: float
    result: float
    created_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(
            timespec="seconds"
        )
    )

    def to_dict(self) -> dict:
        """Преобразует запись в словарь для JSON."""
        return {
            "amount": self.amount,
            "from_currency": self.from_currency,
            "to_currency": self.to_currency,
            "rate": self.rate,
            "result": self.result,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Conversion":
        """Восстанавливает запись из словаря."""
        return cls(
            amount=float(data["amount"]),
            from_currency=str(data["from_currency"]),
            to_currency=str(data["to_currency"]),
            rate=float(data["rate"]),
            result=float(data["result"]),
            created_at=str(data["created_at"]),
        )
