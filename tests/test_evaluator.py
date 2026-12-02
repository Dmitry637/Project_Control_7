"""Тесты разрешения констант и семантических ошибок."""

import unittest

from src.evaluator import resolve_document
from src.errors import SemanticError
from src.parser import parse_source


class EvaluatorTests(unittest.TestCase):
    """Проверяет вычисление констант и вложенных структур."""

    def test_resolves_numeric_constant(self):
        document = parse_source(
            "var PORT := 8080; struct { port = .[PORT]. }"
        )
        self.assertEqual(resolve_document(document), {"port": 8080})

    def test_resolves_forward_reference(self):
        source = (
            "var FIRST := .[SECOND].; "
            "var SECOND := 9; "
            "struct { value = .[FIRST]. }"
        )
        config = resolve_document(parse_source(source))
        self.assertEqual(config["value"], 9)

    def test_resolves_constant_structure(self):
        source = (
            "var DEFAULTS := struct { attempts = 3 }; "
            "struct { service = .[DEFAULTS]. }"
        )
        config = resolve_document(parse_source(source))
        self.assertEqual(config["service"], {"attempts": 3})

    def test_resolves_reference_inside_nested_structure(self):
        source = (
            "var LIMIT := 6; "
            "struct { service = struct { count = .[LIMIT]. } }"
        )
        config = resolve_document(parse_source(source))
        self.assertEqual(config["service"]["count"], 6)

    def test_rejects_undefined_reference(self):
        source = "struct { value = .[MISSING]. }"
        with self.assertRaises(SemanticError):
            resolve_document(parse_source(source))

    def test_rejects_duplicate_constants(self):
        source = "var ITEM := 1; var ITEM := 2; struct { value = 3 }"
        with self.assertRaises(SemanticError):
            resolve_document(parse_source(source))

    def test_rejects_duplicate_fields(self):
        document = parse_source("struct { value = 1, value = 2 }")
        with self.assertRaises(SemanticError):
            resolve_document(document)

    def test_rejects_direct_cycle(self):
        source = "var LOOP := .[LOOP].; struct { value = 1 }"
        with self.assertRaises(SemanticError):
            resolve_document(parse_source(source))

    def test_rejects_indirect_cycle(self):
        source = (
            "var FIRST := .[SECOND].; "
            "var SECOND := .[FIRST].; "
            "struct { value = 1 }"
        )
        with self.assertRaises(SemanticError):
            resolve_document(parse_source(source))


if __name__ == "__main__":
    unittest.main()
