"""CLI на argparse (задание 8)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List, Optional

from app.api_client import RateApiClient
from app.controller import AppController
from app.repository import JsonConversionRepository
from app.service import CurrencyService
from app.view import ConsoleView

DEFAULT_HISTORY_PATH = (
    Path(__file__).resolve().parent.parent / "data" / "history.json"
)


def build_parser() -> argparse.ArgumentParser:
    """Создаёт парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="currency",
        description="Конвертер валют с историей операций.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    convert = subparsers.add_parser(
        "convert", help="конвертировать сумму"
    )
    convert.add_argument("amount", type=float, help="сумма")
    convert.add_argument(
        "from_currency", help="из какой валюты, например USD"
    )
    convert.add_argument(
        "to_currency", help="в какую валюту, например EUR"
    )

    history = subparsers.add_parser("history", help="показать историю")
    history.add_argument(
        "--limit",
        type=int,
        default=10,
        help="сколько последних операций показать (по умолчанию 10)",
    )

    subparsers.add_parser("currencies", help="список доступных валют")
    subparsers.add_parser("clear", help="очистить историю")
    return parser


def build_controller(
    history_path: Optional[Path] = None,
) -> AppController:
    """Собирает приложение из слоёв."""
    repository = JsonConversionRepository(history_path or DEFAULT_HISTORY_PATH)
    service = CurrencyService(RateApiClient(), repository)
    return AppController(service, ConsoleView())


def _configure_stdio() -> None:
    """Не даёт упасть выводу на узких кодировках консоли."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(errors="replace")
            except (ValueError, OSError):
                pass


def main(argv: Optional[List[str]] = None) -> int:
    """Точка входа CLI."""
    _configure_stdio()
    parser = build_parser()
    args = parser.parse_args(argv)
    controller = build_controller()

    if args.command == "convert":
        return controller.convert(
            args.amount, args.from_currency, args.to_currency
        )
    if args.command == "history":
        return controller.history(args.limit)
    if args.command == "currencies":
        return controller.currencies()
    if args.command == "clear":
        return controller.clear()

    parser.error("Неизвестная команда")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
