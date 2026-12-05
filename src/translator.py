"""Трансляция текста учебного конфигурационного языка в данные."""
import pyparsing as pp

from src.errors import ConfigSyntaxError
from src.grammar import PROGRAM

EXPECTED_PREFIX = "Expected "
END_OF_TEXT = "end of text"
END_OF_TEXT_RU = "конец текста"
TOO_DEEP = "слишком глубокая вложенность конструкций"


def describe_error(error):
    """Сформировать фразу 'ожидалось ..., найдено ...' по ошибке разбора."""
    expected = error.msg.removeprefix(EXPECTED_PREFIX)
    found = getattr(error, "found", "")
    text = f"ожидалось {expected}"
    if found:
        text += f", найдено {found}"
    return text.replace(END_OF_TEXT, END_OF_TEXT_RU)


def format_syntax_error(error):
    """Собрать сообщение об ошибке с позицией и подчёркиванием."""
    pointer = " " * (error.col - 1) + "^"
    return (
        f"строка {error.lineno}, столбец {error.col}: "
        f"{describe_error(error)}\n  {error.line}\n  {pointer}"
    )


def parse(text):
    """Разобрать текст и вернуть синтаксическое дерево программы."""
    try:
        return PROGRAM.parse_string(text, parse_all=True)[0]
    except pp.ParseBaseException as error:
        raise ConfigSyntaxError(format_syntax_error(error)) from error
    except RecursionError as error:
        raise ConfigSyntaxError(TOO_DEEP) from error


def translate(text):
    """Преобразовать текст конфигурации в данные (числа, списки, словари)."""
    try:
        return parse(text).evaluate()
    except RecursionError as error:
        raise ConfigSyntaxError(TOO_DEEP) from error
