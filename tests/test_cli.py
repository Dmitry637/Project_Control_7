"""Интеграционные тесты командного интерфейса."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.cli import EXIT_SUCCESS, EXIT_TRANSLATION_ERROR, main


class CliTests(unittest.TestCase):
    """Проверяет чтение stdin и запись выходного файла."""

    def test_reads_stdin_and_writes_output_file(self):
        source = "struct { port = 8080 }"
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "config.toml"
            with patch("sys.stdin") as stdin:
                stdin.read.return_value = source
                result = main(["--output", str(output)])

            self.assertEqual(result, EXIT_SUCCESS)
            self.assertEqual(
                output.read_text(encoding="utf-8"),
                "port = 8080\n",
            )

    def test_returns_error_for_invalid_source(self):
        with patch("sys.stdin") as stdin:
            stdin.read.return_value = "struct { value = 0 }"
            with patch("sys.stderr"):
                result = main(["--output", "unused.toml"])

        self.assertEqual(result, EXIT_TRANSLATION_ERROR)


if __name__ == "__main__":
    unittest.main()
