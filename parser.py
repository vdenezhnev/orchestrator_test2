"""
Модуль для парсинга различных форматов данных.
"""

import re
import json
from typing import Any, Dict, List, Optional, Tuple


class ParserError(Exception):
    """Исключение при ошибках парсинга."""
    pass


class TextParser:
    """Класс для парсинга текстовых данных."""

    @staticmethod
    def parse_key_value(text: str, delimiter: str = '=') -> Dict[str, str]:
        """
        Парсит текст в формате ключ-значение.

        Args:
            text: Текст для парсинга.
            delimiter: Разделитель между ключом и значением.

        Returns:
            Словарь с парами ключ-значение.

        Example:
            >>> TextParser.parse_key_value("name=John\\nage=30")
            {'name': 'John', 'age': '30'}
        """
        result = {}
        for line in text.strip().split('\n'):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            if delimiter in line:
                key, value = line.split(delimiter, 1)
                result[key.strip()] = value.strip()
        return result

    @staticmethod
    def parse_csv_line(line: str, delimiter: str = ',') -> List[str]:
        """
        Парсит строку CSV.

        Args:
            line: Строка CSV.
            delimiter: Разделитель полей.

        Returns:
            Список значений.
        """
        return [field.strip() for field in line.split(delimiter)]

    @staticmethod
    def parse_csv(text: str, delimiter: str = ',', has_header: bool = True) -> Tuple[List[str], List[List[str]]]:
        """
        Парсит CSV текст.

        Args:
            text: Текст в формате CSV.
            delimiter: Разделитель полей.
            has_header: Есть ли заголовок в первой строке.

        Returns:
            Кортеж (заголовки, данные).
        """
        lines = [line for line in text.strip().split('\n') if line.strip()]
        if not lines:
            return [], []

        if has_header:
            headers = TextParser.parse_csv_line(lines[0], delimiter)
            data = [TextParser.parse_csv_line(line, delimiter) for line in lines[1:]]
        else:
            headers = []
            data = [TextParser.parse_csv_line(line, delimiter) for line in lines]

        return headers, data

    @staticmethod
    def extract_numbers(text: str) -> List[float]:
        """
        Извлекает все числа из текста.

        Args:
            text: Текст для анализа.

        Returns:
            Список найденных чисел.
        """
        pattern = r'-?\d+\.?\d*'
        matches = re.findall(pattern, text)
        return [float(m) for m in matches]

    @staticmethod
    def extract_emails(text: str) -> List[str]:
        """
        Извлекает email адреса из текста.

        Args:
            text: Текст для анализа.

        Returns:
            Список найденных email адресов.
        """
        pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        return re.findall(pattern, text)

    @staticmethod
    def extract_urls(text: str) -> List[str]:
        """
        Извлекает URL из текста.

        Args:
            text: Текст для анализа.

        Returns:
            Список найденных URL.
        """
        pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
        return re.findall(pattern, text)


class DataParser:
    """Класс для парсинга структурированных данных."""

    @staticmethod
    def parse_json(text: str) -> Any:
        """
        Парсит JSON строку.

        Args:
            text: JSON строка.

        Returns:
            Распарсенные данные.

        Raises:
            ParserError: При невалидном JSON.
        """
        try:
            return json.loads(text)
        except json.JSONDecodeError as e:
            raise ParserError(f"Ошибка парсинга JSON: {e}")

    @staticmethod
    def parse_ini(text: str) -> Dict[str, Dict[str, str]]:
        """
        Парсит текст в формате INI.

        Args:
            text: Текст в формате INI.

        Returns:
            Словарь секций с их параметрами.

        Example:
            >>> DataParser.parse_ini("[section1]\\nkey=value")
            {'section1': {'key': 'value'}}
        """
        result: Dict[str, Dict[str, str]] = {}
        current_section = 'default'
        result[current_section] = {}

        for line in text.strip().split('\n'):
            line = line.strip()
            if not line or line.startswith('#') or line.startswith(';'):
                continue

            if line.startswith('[') and line.endswith(']'):
                current_section = line[1:-1].strip()
                if current_section not in result:
                    result[current_section] = {}
            elif '=' in line:
                key, value = line.split('=', 1)
                result[current_section][key.strip()] = value.strip()

        if not result.get('default'):
            del result['default']

        return result


def parse_auto(text: str) -> Any:
    """
    Автоматически определяет формат и парсит текст.

    Args:
        text: Текст для парсинга.

    Returns:
        Распарсенные данные.
    """
    text = text.strip()

    if text.startswith('{') or text.startswith('['):
        try:
            return DataParser.parse_json(text)
        except ParserError:
            pass

    if re.search(r'^\[.+\]', text, re.MULTILINE):
        return DataParser.parse_ini(text)

    if '=' in text.split('\n')[0]:
        return TextParser.parse_key_value(text)

    if ',' in text.split('\n')[0]:
        headers, data = TextParser.parse_csv(text)
        return {'headers': headers, 'data': data}

    return text
