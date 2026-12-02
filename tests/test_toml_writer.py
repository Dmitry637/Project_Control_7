"""Тесты преобразования структур в TOML."""

import tomllib
import unittest

from src.toml_writer import render_toml
from src.translator import translate


class TomlWriterTests(unittest.TestCase):
    """Проверяет TOML для корневых и вложенных полей."""

    def test_renders_root_values(self):
        result = render_toml({"port": 8080, "retries": 3})
        self.assertEqual(result, "port = 8080\nretries = 3\n")

    def test_renders_nested_tables(self):
        config = {
            "service": {"port": 8080},
            "database": {"pool_size": 12},
        }
        result = render_toml(config)
        self.assertIn("[service]\nport = 8080", result)
        self.assertIn("[database]\npool_size = 12", result)

    def test_renders_deeply_nested_tables(self):
        config = {"service": {"database": {"pool_size": 4}}}
        result = render_toml(config)
        self.assertIn("[service.database]", result)

    def test_renders_empty_table(self):
        result = render_toml({"service": {}})
        self.assertEqual(result, "[service]\n")

    def test_empty_document_result_is_empty(self):
        self.assertEqual(render_toml({}), "")

    def test_output_is_valid_toml(self):
        source = (
            "struct { port = 8080, "
            "database = struct { pool_size = 5 } }"
        )
        result = translate(source)
        parsed = tomllib.loads(result)
        self.assertEqual(parsed["port"], 8080)
        self.assertEqual(parsed["database"]["pool_size"], 5)

    def test_translates_example_files(self):
        from pathlib import Path

        example = Path("tests/examples/network.conf")
        result = translate(example.read_text(encoding="utf-8"))
        parsed = tomllib.loads(result)
        self.assertEqual(parsed["service"]["port"], 8080)


if __name__ == "__main__":
    unittest.main()
