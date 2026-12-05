"""Слой представления (View) для MVC."""

from __future__ import annotations

import unicodedata
from typing import Dict, List

from app.models import Conversion


def _strip_accents(text: str) -> str:
    """Убирает диакритику, чтобы текст печатался в любой кодировке."""
    normalized = unicodedata.normalize("NFKD", text)
    without_marks = "".join(
        char for char in normalized if not unicodedata.combining(char)
    )
    return without_marks.translate(
        str.maketrans(
            {
                "ł": "l",
                "Ł": "L",
                "ø": "o",
                "Ø": "O",
                "đ": "d",
                "Đ": "D",
                "ß": "ss",
                "æ": "ae",
                "Æ": "AE",
                "œ": "oe",
                "Œ": "OE",
            }
        )
    )


class ConsoleView:
    """Выводит результаты работы приложения в консоль."""

    def show_conversion(self, conversion: Conversion) -> None:
        """Показывает результат одной конвертации."""
        print(
            f"{conversion.amount:.2f} {conversion.from_currency} "
            f"= {conversion.result:.2f} {conversion.to_currency} "
            f"(курс {conversion.rate:.6f})"
        )

    def show_history(self, items: List[Conversion]) -> None:
        """Показывает историю операций."""
        if not items:
            print("История пуста.")
            return

        print("История конвертаций:")
        for index, item in enumerate(items, start=1):
            print(
                f"  {index:>2}. {item.created_at}  "
                f"{item.amount:.2f} {item.from_currency} -> "
                f"{item.result:.2f} {item.to_currency} "
                f"({item.rate:.6f})"
            )

    def show_currencies(self, currencies: Dict[str, str]) -> None:
        """Показывает список доступных валют."""
        print("Доступные валюты:")
        for code in sorted(currencies):
            print(f"  {code}: {_strip_accents(currencies[code])}")

    def show_error(self, message: str) -> None:
        """Показывает сообщение об ошибке."""
        print(f"Ошибка: {message}")

    def show_message(self, message: str) -> None:
        """Показывает нейтральное сообщение."""
        print(message)
