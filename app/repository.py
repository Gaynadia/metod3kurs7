"""Шаблон Repository: хранение истории конвертаций."""

from __future__ import annotations

import json
import os
import tempfile
from abc import ABC, abstractmethod
from pathlib import Path
from typing import List, Optional, Union

from app.models import Conversion

PathLike = Union[str, "os.PathLike[str]"]


class ConversionRepository(ABC):
    """Абстрактный репозиторий истории конвертаций."""

    @abstractmethod
    def add(self, conversion: Conversion) -> None:
        """Сохраняет одну конвертацию."""

    @abstractmethod
    def list(self, limit: Optional[int] = None) -> List[Conversion]:
        """Возвращает последние конвертации."""

    @abstractmethod
    def clear(self) -> None:
        """Очищает историю."""


class JsonConversionRepository(ConversionRepository):
    """Репозиторий, который хранит историю в JSON-файле."""

    def __init__(self, path: PathLike) -> None:
        self.path = Path(path)

    def _load(self) -> List[Conversion]:
        """Читает историю; при ошибке возвращает пустой список."""
        if not self.path.exists():
            return []

        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError, UnicodeError):
            return []

        if not isinstance(raw, list):
            return []

        result: List[Conversion] = []
        for item in raw:
            if not isinstance(item, dict):
                continue
            try:
                result.append(Conversion.from_dict(item))
            except (KeyError, TypeError, ValueError):
                continue
        return result

    def _save(self, items: List[Conversion]) -> None:
        """Атомарно записывает историю в файл."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = [item.to_dict() for item in items]

        descriptor, temporary_path = tempfile.mkstemp(
            dir=str(self.path.parent), prefix=".history-", suffix=".tmp"
        )
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8") as file:
                json.dump(payload, file, ensure_ascii=False, indent=2)
            os.replace(temporary_path, self.path)
        finally:
            if os.path.exists(temporary_path):
                os.unlink(temporary_path)

    def add(self, conversion: Conversion) -> None:
        items = self._load()
        items.append(conversion)
        self._save(items)

    def list(self, limit: Optional[int] = None) -> List[Conversion]:
        items = self._load()
        if limit is None:
            return items
        if limit < 0:
            raise ValueError("limit не может быть отрицательным")
        if limit == 0:
            return []
        return items[-limit:]

    def clear(self) -> None:
        self._save([])
