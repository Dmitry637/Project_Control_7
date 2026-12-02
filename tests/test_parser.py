"""Тесты лексических и синтаксических конструкций варианта 7."""

import unittest

from src.errors import LanguageSyntaxError
from src.model import ConstantReference, StructValue
from src.parser import parse_source


class ParserTests(unittest.TestCase):
    """Проверяет распознавание грамматики учебного языка."""

    def test_parses_positive_integer(self):
        document = parse_source("struct { count = 42 }")
        self.assertEqual(document.root.fields, (("count", 42),))

    def test_parses_nested_structures(self):
        source = "struct { outer = struct { inner = 7 } }"
        document = parse_source(source)
        nested = document.root.fields[0][1]
        self.assertIsInstance(nested, StructValue)
        self.assertEqual(nested.fields, (("inner", 7),))

    def test_parses_identifier_with_underscore_and_digits(self):
        document = parse_source("struct { item_2 = 8 }")
        self.assertEqual(document.root.fields[0][0], "item_2")

    def test_parses_constant_declaration(self):
        document = parse_source(
            "var PORT := 8080; struct { port = .[PORT]. }"
        )
        self.assertEqual(document.constants[0].name, "PORT")

    def test_parses_constant_reference(self):
        document = parse_source("struct { port = .[PORT]. }")
        value = document.root.fields[0][1]
        self.assertIsInstance(value, ConstantReference)
        self.assertEqual(value.name, "PORT")

    def test_ignores_single_line_comment(self):
        document = parse_source(
            "! comment\nstruct { value = 1 }"
        )
        self.assertEqual(document.root.fields, (("value", 1),))

    def test_ignores_multiline_comment(self):
        source = "(comment\nseveral lines\n) struct { value = 2 }"
        document = parse_source(source)
        self.assertEqual(document.root.fields, (("value", 2),))

    def test_ignores_comments_between_tokens(self):
        source = "struct { (comment field\ncomment ) key = 3 }"
        document = parse_source(source)
        self.assertEqual(document.root.fields, (("key", 3),))

    def test_accepts_trailing_comma(self):
        document = parse_source("struct { first = 1, second = 2, }")
        self.assertEqual(len(document.root.fields), 2)

    def test_rejects_zero(self):
        with self.assertRaises(LanguageSyntaxError):
            parse_source("struct { value = 0 }")

    def test_rejects_leading_zero(self):
        with self.assertRaises(LanguageSyntaxError):
            parse_source("struct { value = 01 }")

    def test_rejects_negative_number(self):
        with self.assertRaises(LanguageSyntaxError):
            parse_source("struct { value = -2 }")

    def test_rejects_missing_comma(self):
        with self.assertRaises(LanguageSyntaxError):
            parse_source("struct { first = 1 second = 2 }")

    def test_rejects_invalid_identifier(self):
        with self.assertRaises(LanguageSyntaxError):
            parse_source("struct { 2value = 1 }")

    def test_requires_root_structure(self):
        with self.assertRaises(LanguageSyntaxError):
            parse_source("var VALUE := 1;")


if __name__ == "__main__":
    unittest.main()
