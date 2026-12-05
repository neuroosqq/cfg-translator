"""Командная строка транслятора учебного конфигурационного языка."""
import argparse
import json
import sys
from pathlib import Path

from src.errors import AppError, InputOutputError
from src.translator import translate

EXIT_OK = 0
EXIT_ERROR = 1
INPUT_ENCODING = "utf-8-sig"
OUTPUT_ENCODING = "utf-8"
JSON_INDENT = 2


def build_parser():
    """Создать парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="main",
        description=(
            "Преобразует учебный конфигурационный язык (стандартный ввод) "
            "в JSON-файл."
        ),
    )
    parser.add_argument(
        "-o", "--output", required=True,
        help="путь к выходному JSON-файлу",
    )
    return parser


def read_input(stream):
    """Прочитать байты из потока и декодировать их как UTF-8."""
    try:
        return stream.read().decode(INPUT_ENCODING)
    except (OSError, UnicodeDecodeError) as error:
        raise InputOutputError(
            f"не удалось прочитать стандартный ввод: {error}"
        ) from error


def write_json(path, data):
    """Записать данные в JSON-файл (UTF-8, с отступами)."""
    try:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding=OUTPUT_ENCODING) as out:
            json.dump(data, out, ensure_ascii=False, indent=JSON_INDENT)
            out.write("\n")
    except OSError as error:
        raise InputOutputError(
            f"не удалось записать {path}: {error}"
        ) from error


def run(args, stream):
    """Прочитать конфигурацию, транслировать и сохранить JSON."""
    data = translate(read_input(stream))
    write_json(args.output, data)
    print(f"Результат записан в {args.output}")


def main(argv=None, stdin=None):
    """Запустить транслятор и вернуть код завершения."""
    args = build_parser().parse_args(argv)
    stream = stdin if stdin is not None else sys.stdin.buffer
    try:
        run(args, stream)
    except AppError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return EXIT_ERROR
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())