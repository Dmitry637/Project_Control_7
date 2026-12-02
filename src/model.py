"""Модели синтаксического дерева учебного языка."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TypeAlias


@dataclass(frozen=True)
class ConstantReference:
    """Ссылка на константу, объявленную в исходном документе."""

    name: str


@dataclass(frozen=True)
class StructValue:
    """Структура с упорядоченным набором полей."""

    fields: tuple[tuple[str, Value], ...]


Value: TypeAlias = int | ConstantReference | StructValue


@dataclass(frozen=True)
class ConstantDeclaration:
    """Объявление константы учебного языка."""

    name: str
    value: Value


@dataclass(frozen=True)
class Document:
    """Исходный документ с константами и корневой структурой."""

    constants: tuple[ConstantDeclaration, ...]
    root: StructValue
