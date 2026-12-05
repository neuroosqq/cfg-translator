"""Тесты синтаксических ошибок и сообщений о них."""
import unittest

from src.errors import ConfigSyntaxError
from src.translator import translate


class SyntaxErrorsTest(unittest.TestCase):
    """Каждый некорректный текст даёт ConfigSyntaxError."""

    def assert_fails(self, text):
        """Проверить, что текст не проходит синтаксический разбор."""
        with self.assertRaises(ConfigSyntaxError):
            translate(text)

    def test_empty_input(self):
        self.assert_fails("")
        self.assert_fails("   \n  ")

    def test_garbage_character(self):
        self.assert_fails("@")

    def test_decimal_number(self):
        self.assert_fails("1.5")

    def test_number_followed_by_letters(self):
        self.assert_fails("12abc")

    def test_two_top_level_values(self):
        self.assert_fails("1 2")

    def test_unclosed_string(self):
        self.assert_fails('"abc')

    def test_single_quoted_string(self):
        self.assert_fails("'abc'")

    def test_array_without_apostrophe(self):
        self.assert_fails("(1 2)")

    def test_unclosed_array(self):
        self.assert_fails("'(1 2")

    def test_array_with_commas(self):
        self.assert_fails("'(1, 2)")

    def test_unclosed_dict(self):
        self.assert_fails("{ A = 1")

    def test_missing_comma_in_dict(self):
        self.assert_fails("{ A = 1 B = 2 }")

    def test_missing_equals_in_dict(self):
        self.assert_fails("{ A 1 }")

    def test_missing_value_in_dict(self):
        self.assert_fails("{ A = }")

    def test_lowercase_key(self):
        self.assert_fails("{ a = 1 }")

    def test_key_with_digit(self):
        self.assert_fails("{ A1 = 1 }")

    def test_double_comma(self):
        self.assert_fails("{ A = 1,, B = 2 }")

    def test_error_inside_nested_structure(self):
        self.assert_fails("{ A = '({ B = }) }")


class ErrorMessageTest(unittest.TestCase):
    """Сообщение содержит позицию ошибки."""

    def test_line_and_column(self):
        text = "{\n  A = 1,\n  B = ,\n}"
        with self.assertRaisesRegex(
            ConfigSyntaxError, "строка 3, столбец 7"
        ):
            translate(text)

    def test_message_shows_expected_and_found(self):
        with self.assertRaisesRegex(
            ConfigSyntaxError, "ожидалось '}', найдено 'B'"
        ):
            translate("{ A = 1 B = 2 }")

    def test_message_shows_end_of_text(self):
        with self.assertRaisesRegex(ConfigSyntaxError, "конец текста"):
            translate("'(1 2")

    def test_too_deep_nesting(self):
        text = "'(" * 5000 + ")" * 5000
        with self.assertRaisesRegex(ConfigSyntaxError, "вложенность"):
            translate(text)
