"""Синтаксический анализ исходного языка с помощью Lark."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from lark import Lark, Transformer
from lark.exceptions import UnexpectedInput

from src.errors import LanguageSyntaxError
from src.model import (
    ConstantDeclaration,
    ConstantReference,
    Document,
    StructValue,
)


GRAMMAR_PATH = Path(__file__).with_name("grammar.lark")
ERROR_CONTEXT_LENGTH = 40


class AstBuilder(Transformer):
    """Преобразует дерево Lark в модели исходного документа."""

    def number(self, items: list[Any]) -> int:
        """Преобразует целочисленный токен в значение Python."""
        return int(str(items[0]))

    def field(self, items: list[Any]) -> tuple[str, Any]:
        """Создаёт пару имени поля и его значения."""
        return str(items[0]), items[1]

    def dictionary(self, items: list[Any]) -> StructValue:
        """Создаёт узел структуры с сохранением порядка полей."""
        return StructValue(tuple(items))

    def constant_reference(self, items: list[Any]) -> ConstantReference:
        """Создаёт узел ссылки на именованную константу."""
        return ConstantReference(str(items[0]))

    def constant_declaration(
        self,
        items: list[Any],
    ) -> ConstantDeclaration:
        """Создаёт узел объявления константы."""
        return ConstantDeclaration(str(items[0]), items[1])

    def start(self, items: list[Any]) -> Document:
        """Собирает объявления и корневую структуру документа."""
        declarations = tuple(items[:-1])
        return Document(declarations, items[-1])


def _create_parser() -> Lark:
    """Загружает грамматику и создаёт LALR-парсер."""
    grammar = GRAMMAR_PATH.read_text(encoding="utf-8")
    return Lark(grammar, parser="lalr", start="start")


PARSER = _create_parser()


def parse_source(source: str) -> Document:
    """Разбирает исходный текст и возвращает синтаксическое дерево."""
    try:
        tree = PARSER.parse(source)
    except UnexpectedInput as exc:
        context = exc.get_context(source, span=ERROR_CONTEXT_LENGTH)
        message = (
            f"Синтаксическая ошибка: строка {exc.line}, "
            f"столбец {exc.column}."
        )
        if context.strip():
            message = f"{message}\n{context.strip()}"
        raise LanguageSyntaxError(message) from exc

    return AstBuilder().transform(tree)
