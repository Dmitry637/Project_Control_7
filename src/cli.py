"""Командный интерфейс транслятора."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from src.errors import LanguageError
from src.translator import translate


EXIT_SUCCESS = 0
EXIT_TRANSLATION_ERROR = 1
EXIT_IO_ERROR = 2


def build_argument_parser() -> argparse.ArgumentParser:
    """Создаёт парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description=(
            "Транслятор учебного конфигурационного языка "
            "варианта 7 в TOML."
        )
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        metavar="FILE",
        help="путь к выходному TOML-файлу",
    )
    return parser


def _write_output(output_path: str, content: str) -> None:
    """Записывает полученный TOML в указанный файл."""
    Path(output_path).write_text(content, encoding="utf-8")


def main(argv: Sequence[str] | None = None) -> int:
    """Читает исходный текст из stdin и записывает результат в файл."""
    args = build_argument_parser().parse_args(argv)

    try:
        source = sys.stdin.read()
        output = translate(source)
        _write_output(args.output, output)
    except LanguageError as exc:
        print(f"Ошибка трансляции: {exc}", file=sys.stderr)
        return EXIT_TRANSLATION_ERROR
    except OSError as exc:
        print(f"Ошибка ввода-вывода: {exc}", file=sys.stderr)
        return EXIT_IO_ERROR

    return EXIT_SUCCESS
