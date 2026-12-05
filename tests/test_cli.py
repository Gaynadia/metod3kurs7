"""Тесты CLI на argparse."""

from app.cli import build_parser


def test_parse_convert():
    args = build_parser().parse_args(["convert", "100", "USD", "EUR"])

    assert args.command == "convert"
    assert args.amount == 100.0
    assert args.from_currency == "USD"
    assert args.to_currency == "EUR"


def test_parse_history_default_limit():
    args = build_parser().parse_args(["history"])

    assert args.command == "history"
    assert args.limit == 10


def test_parse_history_limit():
    args = build_parser().parse_args(["history", "--limit", "3"])
    assert args.limit == 3


def test_parse_simple_commands():
    assert build_parser().parse_args(["currencies"]).command == "currencies"
    assert build_parser().parse_args(["clear"]).command == "clear"
