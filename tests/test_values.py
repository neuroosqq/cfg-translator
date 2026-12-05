"""Тесты чисел, строк, массивов и словарей (с учётом вложенности)."""
import unittest

from src.translator import translate


class NumbersTest(unittest.TestCase):
    """Числа: необязательный знак и цифры."""

    def test_plain(self):
        self.assertEqual(translate("42"), 42)

    def test_negative(self):
        self.assertEqual(translate("-17"), -17)

    def test_explicit_plus(self):
        self.assertEqual(translate("+8"), 8)

    def test_zero(self):
        self.assertEqual(translate("0"), 0)

    def test_leading_zeros(self):
        self.assertEqual(translate("007"), 7)

    def test_big_number(self):
        big = "123456789012345678901234567890"
        self.assertEqual(translate(big), int(big))


class StringsTest(unittest.TestCase):
    """Строки в двойных кавычках."""

    def test_simple(self):
        self.assertEqual(translate('"Это строка"'), "Это строка")

    def test_empty(self):
        self.assertEqual(translate('""'), "")

    def test_special_characters(self):
        text = "{ A = 1 }, ![B]; var := '("
        self.assertEqual(translate(f'"{text}"'), text)

    def test_multiline(self):
        self.assertEqual(translate('"a\nb"'), "a\nb")


class ArraysTest(unittest.TestCase):
    """Массивы '( значение значение ... )."""

    def test_empty(self):
        self.assertEqual(translate("'()"), [])
        self.assertEqual(translate("'(   )"), [])

    def test_numbers(self):
        self.assertEqual(translate("'(1 -2 +3)"), [1, -2, 3])

    def test_mixed(self):
        self.assertEqual(translate("'(1 \"a\" '(2))"), [1, "a", [2]])

    def test_nested(self):
        self.assertEqual(
            translate("'(1 '(2 '(3 '())) '())"), [1, [2, [3, []]], []]
        )

    def test_with_newlines(self):
        self.assertEqual(translate("'(\n  1\n  2\n)"), [1, 2])

    def test_array_of_dicts(self):
        text = "'({ A = 1 } { A = 2 })"
        self.assertEqual(translate(text), [{"A": 1}, {"A": 2}])


class DictsTest(unittest.TestCase):
    """Словари { имя = значение, ... }."""

    def test_empty(self):
        self.assertEqual(translate("{}"), {})
        self.assertEqual(translate("{ }"), {})

    def test_one_pair(self):
        self.assertEqual(translate("{ A = 1 }"), {"A": 1})

    def test_several_pairs(self):
        text = '{ A = 1, BB = "x", CCC = -3 }'
        self.assertEqual(translate(text), {"A": 1, "BB": "x", "CCC": -3})

    def test_trailing_comma(self):
        self.assertEqual(translate("{ A = 1, B = 2, }"), {"A": 1, "B": 2})

    def test_nested(self):
        text = "{ A = { B = { C = 1 } } }"
        self.assertEqual(translate(text), {"A": {"B": {"C": 1}}})

    def test_with_arrays(self):
        text = "{ A = '(1 2), B = '() }"
        self.assertEqual(translate(text), {"A": [1, 2], "B": []})

    def test_multiline(self):
        text = "{\n  A = 1,\n  B = 2\n}"
        self.assertEqual(translate(text), {"A": 1, "B": 2})

    def test_key_order_is_kept(self):
        result = translate("{ C = 1, A = 2, B = 3 }")
        self.assertEqual(list(result), ["C", "A", "B"])


class MixedNestingTest(unittest.TestCase):
    """Вложенность массивов и словарей друг в друга."""

    def test_dict_array_dict(self):
        text = "{ A = '({ B = '(1 { C = \"x\" }) }) }"
        expected = {"A": [{"B": [1, {"C": "x"}]}]}
        self.assertEqual(translate(text), expected)
