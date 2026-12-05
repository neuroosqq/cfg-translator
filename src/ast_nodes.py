"""Узлы синтаксического дерева учебного языка и их вычисление."""
import copy
from dataclasses import dataclass

from src.errors import ConfigNameError


@dataclass
class Number:
    """Целое число."""

    value: int

    def evaluate(self, constants):
        """Вернуть значение узла."""
        return self.value


@dataclass
class Text:
    """Строка."""

    value: str

    def evaluate(self, constants):
        """Вернуть значение узла."""
        return self.value


@dataclass
class Array:
    """Массив значений."""

    items: list

    def evaluate(self, constants):
        """Вычислить все элементы массива."""
        return [item.evaluate(constants) for item in self.items]


@dataclass
class Entry:
    """Пара 'имя = значение' внутри словаря."""

    name: str
    value: object
    line: int


@dataclass
class Mapping:
    """Словарь."""

    entries: list

    def evaluate(self, constants):
        """Вычислить значения и проверить, что имена не повторяются."""
        result = {}
        for entry in self.entries:
            if entry.name in result:
                raise ConfigNameError(
                    f"строка {entry.line}: имя {entry.name!r} "
                    "повторяется в словаре"
                )
            result[entry.name] = entry.value.evaluate(constants)
        return result


@dataclass
class ConstRef:
    """Вычисление константы на этапе трансляции: ![имя]."""

    name: str
    line: int
    column: int

    def evaluate(self, constants):
        """Подставить значение ранее объявленной константы."""
        if self.name not in constants:
            raise ConfigNameError(
                f"строка {self.line}, столбец {self.column}: "
                f"константа {self.name!r} не объявлена"
            )
        return copy.deepcopy(constants[self.name])


@dataclass
class Declaration:
    """Объявление константы: var имя := значение."""

    name: str
    value: object
    line: int


@dataclass
class Program:
    """Вся программа: объявления констант и итоговое значение."""

    declarations: list
    value: object

    def evaluate(self):
        """Выполнить объявления по порядку и вычислить итоговое значение."""
        constants = {}
        for declaration in self.declarations:
            if declaration.name in constants:
                raise ConfigNameError(
                    f"строка {declaration.line}: константа "
                    f"{declaration.name!r} уже объявлена"
                )
            constants[declaration.name] = declaration.value.evaluate(
                constants
            )
        return self.value.evaluate(constants)
