"""
Модуль для загрузки данных из различных источников.
"""

import os
import json
from typing import Any, Dict, Optional


class LoaderError(Exception):
    """Исключение при ошибках загрузки данных."""
    pass


class FileLoader:
    """Класс для загрузки данных из файлов."""

    @staticmethod
    def load_text(filepath: str) -> str:
        """
        Загружает текстовый файл.

        Args:
            filepath: Путь к файлу.

        Returns:
            Содержимое файла в виде строки.

        Raises:
            LoaderError: Если файл не найден или не может быть прочитан.
        """
        if not os.path.exists(filepath):
            raise LoaderError(f"Файл не найден: {filepath}")

        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return f.read()
        except IOError as e:
            raise LoaderError(f"Ошибка чтения файла {filepath}: {e}")

    @staticmethod
    def load_json(filepath: str) -> Dict[str, Any]:
        """
        Загружает JSON файл.

        Args:
            filepath: Путь к JSON файлу.

        Returns:
            Словарь с данными из JSON.

        Raises:
            LoaderError: Если файл не найден или содержит невалидный JSON.
        """
        if not os.path.exists(filepath):
            raise LoaderError(f"Файл не найден: {filepath}")

        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            raise LoaderError(f"Невалидный JSON в файле {filepath}: {e}")
        except IOError as e:
            raise LoaderError(f"Ошибка чтения файла {filepath}: {e}")

    @staticmethod
    def load_lines(filepath: str) -> list:
        """
        Загружает файл построчно.

        Args:
            filepath: Путь к файлу.

        Returns:
            Список строк из файла.

        Raises:
            LoaderError: Если файл не найден или не может быть прочитан.
        """
        if not os.path.exists(filepath):
            raise LoaderError(f"Файл не найден: {filepath}")

        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return [line.rstrip('\n') for line in f]
        except IOError as e:
            raise LoaderError(f"Ошибка чтения файла {filepath}: {e}")


def load_from_string(content: str, format_type: str = 'text') -> Any:
    """
    Загружает данные из строки.

    Args:
        content: Строка с данными.
        format_type: Тип формата ('text' или 'json').

    Returns:
        Данные в соответствующем формате.

    Raises:
        LoaderError: При ошибке парсинга.
    """
    if format_type == 'json':
        try:
            return json.loads(content)
        except json.JSONDecodeError as e:
            raise LoaderError(f"Невалидный JSON: {e}")
    return content
