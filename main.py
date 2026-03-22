#!/usr/bin/env python3
"""
CLI интерфейс для загрузки и парсинга данных.

Использование:
    python main.py parse <file> [--format FORMAT] [--output OUTPUT]
    python main.py parse --text "data" [--format FORMAT]
"""

import argparse
import sys
import json
from typing import Any, Optional

from loader import FileLoader, LoaderError, load_from_string
from parser import (
    TextParser,
    DataParser,
    ParserError,
    parse_auto
)


def format_output(data: Any, output_format: str = 'text') -> str:
    """
    Форматирует данные для вывода.

    Args:
        data: Данные для форматирования.
        output_format: Формат вывода ('text' или 'json').

    Returns:
        Отформатированная строка.
    """
    if output_format == 'json':
        return json.dumps(data, indent=2, ensure_ascii=False)

    if isinstance(data, dict):
        lines = []
        for key, value in data.items():
            if isinstance(value, dict):
                lines.append(f"[{key}]")
                for k, v in value.items():
                    lines.append(f"  {k}: {v}")
            else:
                lines.append(f"{key}: {value}")
        return '\n'.join(lines)
    elif isinstance(data, list):
        return '\n'.join(str(item) for item in data)
    else:
        return str(data)


def cmd_parse(args: argparse.Namespace) -> int:
    """
    Обрабатывает команду parse.

    Args:
        args: Аргументы командной строки.

    Returns:
        Код возврата (0 - успех, 1 - ошибка).
    """
    try:
        if args.text:
            content = args.text
        elif args.file:
            content = FileLoader.load_text(args.file)
        else:
            print("Ошибка: укажите файл или текст для парсинга", file=sys.stderr)
            return 1

        parse_format = args.format

        if parse_format == 'auto':
            result = parse_auto(content)
        elif parse_format == 'json':
            result = DataParser.parse_json(content)
        elif parse_format == 'csv':
            headers, data = TextParser.parse_csv(content)
            result = {'headers': headers, 'data': data}
        elif parse_format == 'kv':
            result = TextParser.parse_key_value(content)
        elif parse_format == 'ini':
            result = DataParser.parse_ini(content)
        elif parse_format == 'numbers':
            result = TextParser.extract_numbers(content)
        elif parse_format == 'emails':
            result = TextParser.extract_emails(content)
        elif parse_format == 'urls':
            result = TextParser.extract_urls(content)
        else:
            result = content

        output = format_output(result, args.output_format)

        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(output)
            print(f"Результат сохранен в {args.output}")
        else:
            print(output)

        return 0

    except LoaderError as e:
        print(f"Ошибка загрузки: {e}", file=sys.stderr)
        return 1
    except ParserError as e:
        print(f"Ошибка парсинга: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Неожиданная ошибка: {e}", file=sys.stderr)
        return 1


def create_parser() -> argparse.ArgumentParser:
    """
    Создает парсер аргументов командной строки.

    Returns:
        Настроенный ArgumentParser.
    """
    parser = argparse.ArgumentParser(
        prog='main.py',
        description='CLI инструмент для загрузки и парсинга данных',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:
  python main.py parse data.json --format json
  python main.py parse config.ini --format ini
  python main.py parse data.csv --format csv
  python main.py parse --text "name=John" --format kv
  python main.py parse file.txt --format emails
  python main.py parse file.txt --format auto --output-format json
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='Доступные команды')

    parse_parser = subparsers.add_parser(
        'parse',
        help='Парсинг данных из файла или строки'
    )
    parse_parser.add_argument(
        'file',
        nargs='?',
        help='Путь к файлу для парсинга'
    )
    parse_parser.add_argument(
        '--text', '-t',
        help='Текст для парсинга (вместо файла)'
    )
    parse_parser.add_argument(
        '--format', '-f',
        choices=['auto', 'json', 'csv', 'kv', 'ini', 'numbers', 'emails', 'urls', 'text'],
        default='auto',
        help='Формат входных данных (по умолчанию: auto)'
    )
    parse_parser.add_argument(
        '--output', '-o',
        help='Файл для сохранения результата'
    )
    parse_parser.add_argument(
        '--output-format',
        choices=['text', 'json'],
        default='text',
        help='Формат вывода (по умолчанию: text)'
    )
    parse_parser.set_defaults(func=cmd_parse)

    return parser


def main() -> int:
    """
    Главная функция CLI.

    Returns:
        Код возврата программы.
    """
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 0

    if hasattr(args, 'func'):
        return args.func(args)

    return 0


if __name__ == '__main__':
    sys.exit(main())
