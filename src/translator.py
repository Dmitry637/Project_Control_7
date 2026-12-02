"""Публичная функция трансляции учебного языка в TOML."""

from src.evaluator import resolve_document
from src.parser import parse_source
from src.toml_writer import render_toml


def translate(source: str) -> str:
    """Разбирает, вычисляет и сериализует исходную конфигурацию."""
    document = parse_source(source)
    config = resolve_document(document)
    return render_toml(config)
