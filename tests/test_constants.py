"""Тесты объявления и вычисления констант на этапе трансляции."""
import unittest

from src.errors import ConfigNameError, ConfigSyntaxError
from src.translator import translate


class DeclarationTest(unittest.TestCase):
    """Объявление: var имя := значение."""

    def test_number_constant(self):
        self.assertEqual(translate("var A := 5; ![A]"), 5)

    def test_string_constant(self):
        self.assertEqual(translate('var A := "hi"; ![A]'), "hi")

    def test_array_constant(self):
        self.assertEqual(translate("var A := '(1 2); ![A]"), [1, 2])

    def test_dict_constant(self):
        self.assertEqual(translate("var A := { X = 1 }; ![A]"), {"X": 1})

    def test_several_declarations(self):
        text = "var A := 1;\nvar B := 2;\nvar C := 3;\n'(![A] ![B] ![C])"
        self.assertEqual(translate(text), [1, 2, 3])

    def test_declaration_value_is_nested(self):
        text = "var A := { X = '(1 { Y = 2 }) }; ![A]"
        self.assertEqual(translate(text), {"X": [1, {"Y": 2}]})


class EvaluationTest(unittest.TestCase):
    """![имя] в разных местах."""

    def test_in_array(self):
        self.assertEqual(translate("var A := 7; '(![A] 8)"), [7, 8])

    def test_in_dict(self):
        self.assertEqual(translate("var A := 7; { X = ![A] }"), {"X": 7})

    def test_deeply_nested(self):
        text = "var A := 7; { X = '({ Y = '(![A]) }) }"
        self.assertEqual(translate(text), {"X": [{"Y": [7]}]})

    def test_constant_from_constant(self):
        text = "var A := 1; var B := '(![A] 2); var C := { K = ![B] }; ![C]"
        self.assertEqual(translate(text), {"K": [1, 2]})

    def test_used_many_times(self):
        text = "var A := 3; '(![A] ![A] { X = ![A] })"
        self.assertEqual(translate(text), [3, 3, {"X": 3}])

    def test_values_are_independent_copies(self):
        result = translate("var A := '(1); '(![A] ![A])")
        self.assertEqual(result, [[1], [1]])
        self.assertIsNot(result[0], result[1])

    def test_key_names_may_equal_constant_names(self):
        self.assertEqual(translate("var A := 1; { A = ![A] }"), {"A": 1})


class ConstantErrorsTest(unittest.TestCase):
    """Ошибки при работе с константами."""

    def test_undefined(self):
        with self.assertRaisesRegex(ConfigNameError, "'A' не объявлена"):
            translate("![A]")

    def test_use_before_declaration(self):
        with self.assertRaises(ConfigNameError):
            translate("var B := ![A]; var A := 1; ![B]")

    def test_self_reference(self):
        with self.assertRaises(ConfigNameError):
            translate("var A := ![A]; 1")

    def test_redefinition(self):
        with self.assertRaisesRegex(ConfigNameError, "уже объявлена"):
            translate("var A := 1; var A := 2; 3")

    def test_duplicate_dict_key(self):
        with self.assertRaisesRegex(ConfigNameError, "повторяется"):
            translate("{ A = 1, A = 2 }")

    def test_error_has_line_number(self):
        with self.assertRaisesRegex(ConfigNameError, "строка 3"):
            translate("var A := 1;\n\n{ X = ![B] }")

    def test_missing_semicolon(self):
        with self.assertRaises(ConfigSyntaxError):
            translate("var A := 5 ![A]")

    def test_missing_assign(self):
        with self.assertRaises(ConfigSyntaxError):
            translate("var A = 5; ![A]")

    def test_lowercase_constant_name(self):
        with self.assertRaises(ConfigSyntaxError):
            translate("var a := 5; 1")

    def test_lowercase_in_evaluation(self):
        with self.assertRaises(ConfigSyntaxError):
            translate("var A := 1; ![a]")

    def test_unclosed_evaluation(self):
        with self.assertRaises(ConfigSyntaxError):
            translate("var A := 1; ![A")

    def test_declaration_without_value(self):
        with self.assertRaises(ConfigSyntaxError):
            translate("var A := ; 1")

    def test_only_declarations(self):
        with self.assertRaises(ConfigSyntaxError):
            translate("var A := 1;")
