"""Тесты репозитория истории (шаблон Repository)."""

import json

import pytest

from app.models import Conversion
from app.repository import ConversionRepository, JsonConversionRepository


def make_conversion(**overrides):
    data = {
        "amount": 100.0,
        "from_currency": "USD",
        "to_currency": "EUR",
        "rate": 0.9,
        "result": 90.0,
        "created_at": "2026-01-01T00:00:00+00:00",
    }
    data.update(overrides)
    return Conversion(**data)


def test_add_and_list(tmp_path):
    repository = JsonConversionRepository(tmp_path / "history.json")
    repository.add(make_conversion())
    repository.add(make_conversion(amount=50.0, result=45.0))

    items = repository.list()

    assert len(items) == 2
    assert items[0].amount == 100.0
    assert items[1].amount == 50.0


def test_list_limit_returns_last_items(tmp_path):
    repository = JsonConversionRepository(tmp_path / "history.json")
    for amount in (10.0, 20.0, 30.0):
        repository.add(make_conversion(amount=amount))

    items = repository.list(limit=2)

    assert [item.amount for item in items] == [20.0, 30.0]


def test_list_zero_limit(tmp_path):
    repository = JsonConversionRepository(tmp_path / "history.json")
    repository.add(make_conversion())
    assert repository.list(limit=0) == []


def test_list_negative_limit_raises(tmp_path):
    repository = JsonConversionRepository(tmp_path / "history.json")
    with pytest.raises(ValueError):
        repository.list(limit=-1)


def test_clear(tmp_path):
    repository = JsonConversionRepository(tmp_path / "history.json")
    repository.add(make_conversion())
    repository.clear()
    assert repository.list() == []


def test_missing_file_returns_empty_list(tmp_path):
    repository = JsonConversionRepository(tmp_path / "missing.json")
    assert repository.list() == []


def test_corrupt_file_returns_empty_list(tmp_path):
    path = tmp_path / "history.json"
    path.write_text("{это не json", encoding="utf-8")
    repository = JsonConversionRepository(path)
    assert repository.list() == []


def test_nested_directory_is_created(tmp_path):
    path = tmp_path / "data" / "nested" / "history.json"
    repository = JsonConversionRepository(path)
    repository.add(make_conversion())
    assert path.exists()


def test_stored_file_is_valid_json(tmp_path):
    path = tmp_path / "history.json"
    repository = JsonConversionRepository(path)
    repository.add(make_conversion())

    data = json.loads(path.read_text(encoding="utf-8"))
    assert data[0]["from_currency"] == "USD"


def test_abstract_repository_cannot_be_instantiated():
    with pytest.raises(TypeError):
        ConversionRepository()
