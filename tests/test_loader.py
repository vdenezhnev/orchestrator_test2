"""
Unit тесты для модуля loader.
"""

import json
import os
import tempfile
import pytest

from loader import FileLoader, LoaderError, load_from_string


class TestFileLoader:
    """Тесты для класса FileLoader."""

    def test_load_text_success(self, tmp_path):
        """Тест успешной загрузки текстового файла."""
        test_content = "Hello, World!\nLine 2"
        test_file = tmp_path / "test.txt"
        test_file.write_text(test_content, encoding='utf-8')

        result = FileLoader.load_text(str(test_file))
        assert result == test_content

    def test_load_text_file_not_found(self):
        """Тест ошибки при отсутствии файла."""
        with pytest.raises(LoaderError) as exc_info:
            FileLoader.load_text("/nonexistent/path/file.txt")
        assert "Файл не найден" in str(exc_info.value)

    def test_load_text_utf8_encoding(self, tmp_path):
        """Тест загрузки файла с UTF-8 символами."""
        test_content = "Привет мир! 你好世界"
        test_file = tmp_path / "utf8.txt"
        test_file.write_text(test_content, encoding='utf-8')

        result = FileLoader.load_text(str(test_file))
        assert result == test_content

    def test_load_json_success(self, tmp_path):
        """Тест успешной загрузки JSON файла."""
        test_data = {"name": "John", "age": 30, "items": [1, 2, 3]}
        test_file = tmp_path / "test.json"
        test_file.write_text(json.dumps(test_data), encoding='utf-8')

        result = FileLoader.load_json(str(test_file))
        assert result == test_data

    def test_load_json_file_not_found(self):
        """Тест ошибки при отсутствии JSON файла."""
        with pytest.raises(LoaderError) as exc_info:
            FileLoader.load_json("/nonexistent/path/file.json")
        assert "Файл не найден" in str(exc_info.value)

    def test_load_json_invalid_json(self, tmp_path):
        """Тест ошибки при невалидном JSON."""
        test_file = tmp_path / "invalid.json"
        test_file.write_text("{invalid json}", encoding='utf-8')

        with pytest.raises(LoaderError) as exc_info:
            FileLoader.load_json(str(test_file))
        assert "Невалидный JSON" in str(exc_info.value)

    def test_load_json_nested(self, tmp_path):
        """Тест загрузки вложенного JSON."""
        test_data = {
            "level1": {
                "level2": {
                    "level3": "value"
                }
            },
            "array": [{"a": 1}, {"b": 2}]
        }
        test_file = tmp_path / "nested.json"
        test_file.write_text(json.dumps(test_data), encoding='utf-8')

        result = FileLoader.load_json(str(test_file))
        assert result == test_data

    def test_load_lines_success(self, tmp_path):
        """Тест загрузки файла построчно."""
        test_content = "Line 1\nLine 2\nLine 3"
        test_file = tmp_path / "lines.txt"
        test_file.write_text(test_content, encoding='utf-8')

        result = FileLoader.load_lines(str(test_file))
        assert result == ["Line 1", "Line 2", "Line 3"]

    def test_load_lines_file_not_found(self):
        """Тест ошибки при отсутствии файла."""
        with pytest.raises(LoaderError) as exc_info:
            FileLoader.load_lines("/nonexistent/path/file.txt")
        assert "Файл не найден" in str(exc_info.value)

    def test_load_lines_empty_file(self, tmp_path):
        """Тест загрузки пустого файла."""
        test_file = tmp_path / "empty.txt"
        test_file.write_text("", encoding='utf-8')

        result = FileLoader.load_lines(str(test_file))
        assert result == []

    def test_load_lines_strips_newlines(self, tmp_path):
        """Тест что символы новой строки удаляются."""
        test_content = "Line 1\nLine 2\r\nLine 3"
        test_file = tmp_path / "lines.txt"
        test_file.write_text(test_content, encoding='utf-8')

        result = FileLoader.load_lines(str(test_file))
        for line in result:
            assert '\n' not in line


class TestLoadFromString:
    """Тесты для функции load_from_string."""

    def test_load_text_format(self):
        """Тест загрузки в текстовом формате."""
        content = "Hello, World!"
        result = load_from_string(content, 'text')
        assert result == content

    def test_load_json_format(self):
        """Тест загрузки в JSON формате."""
        content = '{"key": "value"}'
        result = load_from_string(content, 'json')
        assert result == {"key": "value"}

    def test_load_json_array(self):
        """Тест загрузки JSON массива."""
        content = '[1, 2, 3]'
        result = load_from_string(content, 'json')
        assert result == [1, 2, 3]

    def test_load_invalid_json_raises_error(self):
        """Тест ошибки при невалидном JSON."""
        content = "not valid json"
        with pytest.raises(LoaderError) as exc_info:
            load_from_string(content, 'json')
        assert "Невалидный JSON" in str(exc_info.value)

    def test_load_default_format_is_text(self):
        """Тест что формат по умолчанию - text."""
        content = "some content"
        result = load_from_string(content)
        assert result == content
