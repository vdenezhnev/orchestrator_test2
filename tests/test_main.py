"""
Unit тесты для модуля main (CLI).
"""

import json
import pytest
import sys
from io import StringIO
from unittest.mock import patch

from main import create_parser, cmd_parse, format_output, main


class TestCreateParser:
    """Тесты для функции create_parser."""

    def test_parser_created(self):
        """Тест что парсер создается."""
        parser = create_parser()
        assert parser is not None

    def test_parse_command_exists(self):
        """Тест что команда parse существует."""
        parser = create_parser()
        args = parser.parse_args(['parse', 'test.txt'])
        assert args.command == 'parse'

    def test_parse_command_with_format(self):
        """Тест команды parse с опцией format."""
        parser = create_parser()
        args = parser.parse_args(['parse', 'test.txt', '--format', 'json'])
        assert args.format == 'json'

    def test_parse_command_with_text(self):
        """Тест команды parse с опцией text."""
        parser = create_parser()
        args = parser.parse_args(['parse', '--text', 'some data'])
        assert args.text == 'some data'

    def test_parse_command_with_output(self):
        """Тест команды parse с опцией output."""
        parser = create_parser()
        args = parser.parse_args(['parse', 'test.txt', '--output', 'out.txt'])
        assert args.output == 'out.txt'

    def test_parse_command_with_output_format(self):
        """Тест команды parse с опцией output-format."""
        parser = create_parser()
        args = parser.parse_args(['parse', 'test.txt', '--output-format', 'json'])
        assert args.output_format == 'json'

    def test_default_format_is_auto(self):
        """Тест что формат по умолчанию - auto."""
        parser = create_parser()
        args = parser.parse_args(['parse', 'test.txt'])
        assert args.format == 'auto'

    def test_short_options(self):
        """Тест коротких опций."""
        parser = create_parser()
        args = parser.parse_args(['parse', '-t', 'data', '-f', 'json', '-o', 'out.txt'])
        assert args.text == 'data'
        assert args.format == 'json'
        assert args.output == 'out.txt'


class TestFormatOutput:
    """Тесты для функции format_output."""

    def test_format_dict_as_text(self):
        """Тест форматирования словаря как текст."""
        data = {"name": "John", "age": 30}
        result = format_output(data, 'text')
        assert "name: John" in result
        assert "age: 30" in result

    def test_format_dict_as_json(self):
        """Тест форматирования словаря как JSON."""
        data = {"name": "John"}
        result = format_output(data, 'json')
        parsed = json.loads(result)
        assert parsed == data

    def test_format_list_as_text(self):
        """Тест форматирования списка как текст."""
        data = [1, 2, 3]
        result = format_output(data, 'text')
        assert "1" in result
        assert "2" in result
        assert "3" in result

    def test_format_list_as_json(self):
        """Тест форматирования списка как JSON."""
        data = [1, 2, 3]
        result = format_output(data, 'json')
        parsed = json.loads(result)
        assert parsed == data

    def test_format_nested_dict(self):
        """Тест форматирования вложенного словаря."""
        data = {"section": {"key": "value"}}
        result = format_output(data, 'text')
        assert "[section]" in result
        assert "key: value" in result

    def test_format_string(self):
        """Тест форматирования строки."""
        data = "hello"
        result = format_output(data, 'text')
        assert result == "hello"


class TestCmdParse:
    """Тесты для функции cmd_parse."""

    def test_parse_text_kv(self):
        """Тест парсинга текста в формате ключ-значение."""
        parser = create_parser()
        args = parser.parse_args(['parse', '--text', 'name=John', '--format', 'kv'])

        with patch('sys.stdout', new=StringIO()) as mock_stdout:
            result = cmd_parse(args)
            output = mock_stdout.getvalue()

        assert result == 0
        assert "name: John" in output

    def test_parse_text_json(self):
        """Тест парсинга JSON текста."""
        parser = create_parser()
        args = parser.parse_args(['parse', '--text', '{"key": "value"}', '--format', 'json'])

        with patch('sys.stdout', new=StringIO()) as mock_stdout:
            result = cmd_parse(args)
            output = mock_stdout.getvalue()

        assert result == 0
        assert "key: value" in output

    def test_parse_text_numbers(self):
        """Тест извлечения чисел из текста."""
        parser = create_parser()
        args = parser.parse_args(['parse', '--text', 'I have 3 apples', '--format', 'numbers'])

        with patch('sys.stdout', new=StringIO()) as mock_stdout:
            result = cmd_parse(args)
            output = mock_stdout.getvalue()

        assert result == 0
        assert "3.0" in output

    def test_parse_text_emails(self):
        """Тест извлечения email из текста."""
        parser = create_parser()
        args = parser.parse_args(['parse', '--text', 'Contact: test@example.com', '--format', 'emails'])

        with patch('sys.stdout', new=StringIO()) as mock_stdout:
            result = cmd_parse(args)
            output = mock_stdout.getvalue()

        assert result == 0
        assert "test@example.com" in output

    def test_parse_text_urls(self):
        """Тест извлечения URL из текста."""
        parser = create_parser()
        args = parser.parse_args(['parse', '--text', 'Visit https://example.com', '--format', 'urls'])

        with patch('sys.stdout', new=StringIO()) as mock_stdout:
            result = cmd_parse(args)
            output = mock_stdout.getvalue()

        assert result == 0
        assert "https://example.com" in output

    def test_parse_file_success(self, tmp_path):
        """Тест парсинга файла."""
        test_file = tmp_path / "test.txt"
        test_file.write_text('{"key": "value"}', encoding='utf-8')

        parser = create_parser()
        args = parser.parse_args(['parse', str(test_file), '--format', 'json'])

        with patch('sys.stdout', new=StringIO()) as mock_stdout:
            result = cmd_parse(args)
            output = mock_stdout.getvalue()

        assert result == 0
        assert "key: value" in output

    def test_parse_file_not_found(self):
        """Тест ошибки при отсутствии файла."""
        parser = create_parser()
        args = parser.parse_args(['parse', '/nonexistent/file.txt'])

        with patch('sys.stderr', new=StringIO()) as mock_stderr:
            result = cmd_parse(args)
            error_output = mock_stderr.getvalue()

        assert result == 1
        assert "Ошибка загрузки" in error_output

    def test_parse_no_input_error(self):
        """Тест ошибки при отсутствии входных данных."""
        parser = create_parser()
        args = parser.parse_args(['parse'])

        with patch('sys.stderr', new=StringIO()) as mock_stderr:
            result = cmd_parse(args)
            error_output = mock_stderr.getvalue()

        assert result == 1
        assert "укажите файл или текст" in error_output

    def test_parse_output_to_file(self, tmp_path):
        """Тест сохранения результата в файл."""
        output_file = tmp_path / "output.txt"

        parser = create_parser()
        args = parser.parse_args([
            'parse', '--text', 'name=John',
            '--format', 'kv',
            '--output', str(output_file)
        ])

        with patch('sys.stdout', new=StringIO()):
            result = cmd_parse(args)

        assert result == 0
        assert output_file.exists()
        content = output_file.read_text()
        assert "name: John" in content

    def test_parse_json_output_format(self):
        """Тест вывода в формате JSON."""
        parser = create_parser()
        args = parser.parse_args([
            'parse', '--text', 'name=John',
            '--format', 'kv',
            '--output-format', 'json'
        ])

        with patch('sys.stdout', new=StringIO()) as mock_stdout:
            result = cmd_parse(args)
            output = mock_stdout.getvalue()

        assert result == 0
        parsed = json.loads(output.strip())
        assert parsed == {"name": "John"}


class TestMain:
    """Тесты для функции main."""

    def test_main_no_command(self):
        """Тест вызова без команды."""
        with patch.object(sys, 'argv', ['main.py']):
            with patch('sys.stdout', new=StringIO()):
                result = main()
        assert result == 0

    def test_main_with_parse_command(self):
        """Тест вызова с командой parse."""
        with patch.object(sys, 'argv', ['main.py', 'parse', '--text', 'test']):
            with patch('sys.stdout', new=StringIO()):
                result = main()
        assert result == 0
