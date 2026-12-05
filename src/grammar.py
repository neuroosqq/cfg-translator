"""Грамматика учебного конфигурационного языка (библиотека pyparsing)."""
import pyparsing as pp

from src.ast_nodes import (
    Array,
    ConstRef,
    Declaration,
    Entry,
    Mapping,
    Number,
    Program,
    Text,
)

NAME = pp.Regex(r"[A-Z]+").set_name("имя из заглавных латинских букв")
NUMBER = pp.Regex(r"[+-]?\d+").set_name("число")
STRING = pp.Regex(r'"[^"]*"').set_name("строка")

ARRAY_OPEN = pp.Suppress("'(")
ARRAY_CLOSE = pp.Suppress(")")
DICT_OPEN = pp.Suppress("{")
DICT_CLOSE = pp.Suppress("}")
EQUALS = pp.Suppress("=")
CONST_OPEN = pp.Suppress("![")
CONST_CLOSE = pp.Suppress("]")
ASSIGN = pp.Suppress(":=")
SEMICOLON = pp.Suppress(";")
VAR = pp.Suppress(pp.Keyword("var"))


def make_number(tokens):
    """Создать узел числа."""
    return Number(int(tokens[0]))


def make_text(tokens):
    """Создать узел строки (кавычки отбрасываются)."""
    return Text(tokens[0][1:-1])


def make_array(tokens):
    """Создать узел массива."""
    return Array(list(tokens))


def make_entry(string, location, tokens):
    """Создать пару 'имя = значение' с номером строки."""
    return Entry(tokens[0], tokens[1], pp.lineno(location, string))


def make_mapping(tokens):
    """Создать узел словаря."""
    return Mapping(list(tokens))


def make_const_ref(string, location, tokens):
    """Создать узел вычисления константы с позицией в тексте."""
    line = pp.lineno(location, string)
    return ConstRef(tokens[0], line, pp.col(location, string))


def make_declaration(string, location, tokens):
    """Создать объявление константы с номером строки."""
    return Declaration(tokens[0], tokens[1], pp.lineno(location, string))


def make_program(tokens):
    """Создать программу: все объявления и итоговое значение."""
    return Program(list(tokens[:-1]), tokens[-1])


def build_value():
    """Построить правило для значения (числа, строки, массива, словаря)."""
    value = pp.Forward().set_name("значение")
    array = ARRAY_OPEN - pp.ZeroOrMore(value) - ARRAY_CLOSE
    entry = NAME - EQUALS - value
    entries = pp.DelimitedList(entry, allow_trailing_delim=True)
    mapping = DICT_OPEN - pp.Optional(entries) - DICT_CLOSE
    const_ref = CONST_OPEN - NAME - CONST_CLOSE
    NUMBER.set_parse_action(make_number)
    STRING.set_parse_action(make_text)
    array.set_parse_action(make_array)
    entry.set_parse_action(make_entry)
    mapping.set_parse_action(make_mapping)
    const_ref.set_parse_action(make_const_ref)
    value <<= (NUMBER | STRING | array | mapping | const_ref).set_name(
        "значение"
    )
    return value


def build_program():
    """Построить правило для всей программы."""
    value = build_value()
    declaration = VAR - NAME - ASSIGN - value - SEMICOLON
    declaration.set_parse_action(make_declaration)
    program = pp.ZeroOrMore(declaration) + value
    program.set_parse_action(make_program)
    return program


PROGRAM = build_program()
