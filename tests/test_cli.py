"""Тесты командной строки: стандартный ввод и выходной JSON-файл."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from src.main import EXIT_ERROR, EXIT_OK, main


def run_cli(raw, name="result.json"):
    """Запустить main с заданными байтами на входе.

    Возвращает (код, прочитанный JSON или None, текст stderr).
    """
    stderr = io.StringIO()
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / name
        with contextlib.redirect_stderr(stderr):
            with contextlib.redirect_stdout(io.StringIO()):
                code = main(["-o", str(path)], stdin=io.BytesIO(raw))
        data = None
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
    return code, data, stderr.getvalue()


class CliSuccessTest(unittest.TestCase):
    """Успешная трансляция."""

    def test_writes_json(self):
        code, data, _ = run_cli(b"var A := 5; { X = ![A] }")
        self.assertEqual(code, EXIT_OK)
        self.assertEqual(data, {"X": 5})

    def test_utf8_text(self):
        code, data, _ = run_cli('{ NAME = "Борщ" }'.encode("utf-8"))
        self.assertEqual(code, EXIT_OK)
        self.assertEqual(data, {"NAME": "Борщ"})

    def test_utf8_bom_is_ignored(self):
        raw = b"\xef\xbb\xbf" + b"'(1 2)"
        code, data, _ = run_cli(raw)
        self.assertEqual(code, EXIT_OK)
        self.assertEqual(data, [1, 2])

    def test_cyrillic_is_not_escaped(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "out" / "nested" / "result.json"
            raw = '"привет"'.encode("utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                main(["-o", str(path)], stdin=io.BytesIO(raw))
            text = path.read_text(encoding="utf-8")
        self.assertIn("привет", text)


class CliErrorTest(unittest.TestCase):
    """Ошибки: код 1, сообщение в stderr, файл не создаётся."""

    def test_syntax_error(self):
        code, data, stderr = run_cli(b"{ A = }")
        self.assertEqual(code, EXIT_ERROR)
        self.assertIsNone(data)
        self.assertIn("Ошибка:", stderr)
        self.assertIn("строка 1", stderr)

    def test_name_error(self):
        code, data, stderr = run_cli(b"![A]")
        self.assertEqual(code, EXIT_ERROR)
        self.assertIsNone(data)
        self.assertIn("не объявлена", stderr)

    def test_invalid_utf8(self):
        code, _, stderr = run_cli(b"\xff\xfe\xfa")
        self.assertEqual(code, EXIT_ERROR)
        self.assertIn("Ошибка:", stderr)

    def test_output_path_is_directory(self):
        stderr = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            with contextlib.redirect_stderr(stderr):
                code = main(["-o", tmp], stdin=io.BytesIO(b"1"))
        self.assertEqual(code, EXIT_ERROR)

    def test_output_option_is_required(self):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                main([], stdin=io.BytesIO(b"1"))
