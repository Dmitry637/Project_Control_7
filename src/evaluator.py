"""Проверка констант и вычисление ссылок во время трансляции."""

from __future__ import annotations

from src.errors import SemanticError
from src.model import (
    ConstantDeclaration,
    ConstantReference,
    Document,
    StructValue,
    Value,
)


ResolvedValue = int | dict[str, "ResolvedValue"]


def _build_constant_table(
    declarations: tuple[ConstantDeclaration, ...],
) -> dict[str, Value]:
    """Создаёт таблицу констант и проверяет повторные объявления."""
    constants: dict[str, Value] = {}

    for declaration in declarations:
        if declaration.name in constants:
            raise SemanticError(
                f"Константа '{declaration.name}' объявлена повторно."
            )
        constants[declaration.name] = declaration.value

    return constants


def _resolve_constant(
    name: str,
    constants: dict[str, Value],
    resolved: dict[str, ResolvedValue],
    active: frozenset[str],
) -> ResolvedValue:
    """Вычисляет константу с обнаружением циклических ссылок."""
    if name in resolved:
        return resolved[name]

    if name not in constants:
        raise SemanticError(f"Константа '{name}' не объявлена.")

    if name in active:
        raise SemanticError(
            f"Обнаружена циклическая ссылка на константу '{name}'."
        )

    value = _resolve_value(
        constants[name],
        constants,
        resolved,
        active | {name},
    )
    resolved[name] = value
    return value


def _resolve_struct(
    value: StructValue,
    constants: dict[str, Value],
    resolved: dict[str, ResolvedValue],
    active: frozenset[str],
) -> dict[str, ResolvedValue]:
    """Вычисляет поля структуры и проверяет уникальность имён."""
    result: dict[str, ResolvedValue] = {}

    for name, field_value in value.fields:
        if name in result:
            raise SemanticError(
                f"Поле '{name}' объявлено в структуре повторно."
            )
        result[name] = _resolve_value(
            field_value,
            constants,
            resolved,
            active,
        )

    return result


def _resolve_value(
    value: Value,
    constants: dict[str, Value],
    resolved: dict[str, ResolvedValue],
    active: frozenset[str],
) -> ResolvedValue:
    """Вычисляет числовое значение, структуру или ссылку."""
    if isinstance(value, int):
        return value

    if isinstance(value, ConstantReference):
        return _resolve_constant(
            value.name,
            constants,
            resolved,
            active,
        )

    return _resolve_struct(value, constants, resolved, active)


def resolve_document(document: Document) -> dict[str, ResolvedValue]:
    """Проверяет константы и возвращает вычисленную корневую структуру."""
    constants = _build_constant_table(document.constants)
    resolved: dict[str, ResolvedValue] = {}

    for name in constants:
        _resolve_constant(name, constants, resolved, frozenset())

    return _resolve_struct(
        document.root,
        constants,
        resolved,
        frozenset(),
    )
