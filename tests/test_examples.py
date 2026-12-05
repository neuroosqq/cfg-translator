"""Тесты трёх примеров конфигураций из разных предметных областей."""
import unittest
from pathlib import Path

from src.translator import translate

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def translate_example(name):
    """Транслировать файл примера из папки examples."""
    text = (EXAMPLES / name).read_text(encoding="utf-8")
    return translate(text)


class ServerExampleTest(unittest.TestCase):
    """Предметная область: настройка веб-сервера."""

    def test_server(self):
        data = translate_example("server.cfg")
        self.assertEqual(
            data["SERVER"],
            {"HOST": "localhost", "PORT": 8080, "TIMEOUT": 30},
        )
        self.assertEqual(data["LIMITS"], {"CONNECTIONS": 100, "RETRIES": 3})
        self.assertEqual(data["ADMINS"], ["alice", "bob"])
        self.assertEqual(data["ALLOWEDPORTS"], [80, 443, 8080])


class RecipeExampleTest(unittest.TestCase):
    """Предметная область: кулинарный рецепт."""

    def test_recipe(self):
        data = translate_example("recipe.cfg")
        self.assertEqual(data["NAME"], "Борщ")
        self.assertEqual(data["SERVINGS"], 4)
        self.assertEqual(len(data["INGREDIENTS"]), 3)
        self.assertEqual(
            data["INGREDIENTS"][0],
            {"NAME": "свёкла", "AMOUNT": 300, "UNIT": "г"},
        )
        self.assertEqual(len(data["STEPS"]), 3)


class SmartHomeExampleTest(unittest.TestCase):
    """Предметная область: умный дом."""

    def test_smart_home(self):
        data = translate_example("smarthome.cfg")
        self.assertEqual(data["HOME"], "Квартира 12")
        self.assertEqual(
            data["HEATING"], {"DAY": 22, "NIGHT": 18, "FROSTLIMIT": -5}
        )
        self.assertEqual(data["ROOMS"], ["гостиная", "спальня", "кухня"])
        self.assertEqual(data["SENSORS"][1]["ACTIVE"], 0)
