"""Формирование TOML из вычисленной структуры."""

from __future__ import annotations

from src.evaluator import ResolvedValue


TABLE_SEPARATOR = "."
ASSIGNMENT_OPERATOR = " = "


def _render_table(
    table: dict[str, ResolvedValue],
    path: tuple[str, ...],
    lines: list[str],
) -> None:
    """Добавляет скалярные поля и вложенные таблицы в TOML."""
    if path:
        if lines:
            lines.append("")
        table_name = TABLE_SEPARATOR.join(path)
        lines.append(f"[{table_name}]")

    for name, value in table.items():
        if isinstance(value, dict):
            continue
        lines.append(f"{name}{ASSIGNMENT_OPERATOR}{value}")

    for name, value in table.items():
        if isinstance(value, dict):
            _render_table(value, path + (name,), lines)


def render_toml(config: dict[str, ResolvedValue]) -> str:
    """Преобразует вычисленную конфигурацию в текст TOML."""
    lines: list[str] = []
    _render_table(config, (), lines)

    if not lines:
        return ""

    return "\n".join(lines) + "\n"
