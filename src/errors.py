"""Классы ошибок приложения."""


class AppError(Exception):
    """Базовая ошибка приложения."""


class ConfigSyntaxError(AppError):
    """Синтаксическая ошибка во входном тексте."""


class ConfigNameError(AppError):
    """Ошибка имён: неизвестная или повторно объявленная константа."""


class InputOutputError(AppError):
    """Ошибка чтения входных данных или записи результата."""
