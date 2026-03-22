"""
Unit тесты для модуля parser.
"""

import pytest

from parser import (
    TextParser,
    DataParser,
    ParserError,
    parse_auto
)


class TestTextParser:
    """Тесты для класса TextParser."""

    class TestParseKeyValue:
        """Тесты для метода parse_key_value."""

        def test_simple_key_value(self):
            """Тест парсинга простых пар ключ-значение."""
            text = "name=John\nage=30"
            result = TextParser.parse_key_value(text)
            assert result == {"name": "John", "age": "30"}

        def test_custom_delimiter(self):
            """Тест парсинга с пользовательским разделителем."""
            text = "name:John\nage:30"
            result = TextParser.parse_key_value(text, delimiter=':')
            assert result == {"name": "John", "age": "30"}

        def test_ignores_comments(self):
            """Тест что комментарии игнорируются."""
            text = "name=John\n# this is a comment\nage=30"
            result = TextParser.parse_key_value(text)
            assert result == {"name": "John", "age": "30"}

        def test_ignores_empty_lines(self):
            """Тест что пустые строки игнорируются."""
            text = "name=John\n\n\nage=30"
            result = TextParser.parse_key_value(text)
            assert result == {"name": "John", "age": "30"}

        def test_strips_whitespace(self):
            """Тест что пробелы удаляются."""
            text = "  name  =  John  \n  age  =  30  "
            result = TextParser.parse_key_value(text)
            assert result == {"name": "John", "age": "30"}

        def test_value_with_equals_sign(self):
            """Тест значения содержащего знак равенства."""
            text = "equation=x=y+z"
            result = TextParser.parse_key_value(text)
            assert result == {"equation": "x=y+z"}

        def test_empty_input(self):
            """Тест пустого ввода."""
            result = TextParser.parse_key_value("")
            assert result == {}

    class TestParseCsvLine:
        """Тесты для метода parse_csv_line."""

        def test_simple_csv_line(self):
            """Тест парсинга простой CSV строки."""
            line = "a,b,c"
            result = TextParser.parse_csv_line(line)
            assert result == ["a", "b", "c"]

        def test_csv_line_with_spaces(self):
            """Тест что пробелы удаляются."""
            line = "  a  ,  b  ,  c  "
            result = TextParser.parse_csv_line(line)
            assert result == ["a", "b", "c"]

        def test_custom_delimiter(self):
            """Тест с пользовательским разделителем."""
            line = "a;b;c"
            result = TextParser.parse_csv_line(line, delimiter=';')
            assert result == ["a", "b", "c"]

    class TestParseCsv:
        """Тесты для метода parse_csv."""

        def test_csv_with_header(self):
            """Тест парсинга CSV с заголовком."""
            text = "name,age\nJohn,30\nJane,25"
            headers, data = TextParser.parse_csv(text)
            assert headers == ["name", "age"]
            assert data == [["John", "30"], ["Jane", "25"]]

        def test_csv_without_header(self):
            """Тест парсинга CSV без заголовка."""
            text = "John,30\nJane,25"
            headers, data = TextParser.parse_csv(text, has_header=False)
            assert headers == []
            assert data == [["John", "30"], ["Jane", "25"]]

        def test_empty_csv(self):
            """Тест пустого CSV."""
            headers, data = TextParser.parse_csv("")
            assert headers == []
            assert data == []

    class TestExtractNumbers:
        """Тесты для метода extract_numbers."""

        def test_extract_integers(self):
            """Тест извлечения целых чисел."""
            text = "I have 3 apples and 5 oranges"
            result = TextParser.extract_numbers(text)
            assert result == [3.0, 5.0]

        def test_extract_floats(self):
            """Тест извлечения дробных чисел."""
            text = "Price: 19.99, Discount: 5.5%"
            result = TextParser.extract_numbers(text)
            assert result == [19.99, 5.5]

        def test_extract_negative_numbers(self):
            """Тест извлечения отрицательных чисел."""
            text = "Temperature: -15 to 30 degrees"
            result = TextParser.extract_numbers(text)
            assert result == [-15.0, 30.0]

        def test_no_numbers(self):
            """Тест текста без чисел."""
            text = "no numbers here"
            result = TextParser.extract_numbers(text)
            assert result == []

    class TestExtractEmails:
        """Тесты для метода extract_emails."""

        def test_extract_simple_email(self):
            """Тест извлечения простого email."""
            text = "Contact: john@example.com"
            result = TextParser.extract_emails(text)
            assert result == ["john@example.com"]

        def test_extract_multiple_emails(self):
            """Тест извлечения нескольких email."""
            text = "john@example.com and jane@test.org"
            result = TextParser.extract_emails(text)
            assert result == ["john@example.com", "jane@test.org"]

        def test_email_with_special_chars(self):
            """Тест email со специальными символами."""
            text = "test.user+tag@sub.domain.com"
            result = TextParser.extract_emails(text)
            assert result == ["test.user+tag@sub.domain.com"]

        def test_no_emails(self):
            """Тест текста без email."""
            text = "no emails here"
            result = TextParser.extract_emails(text)
            assert result == []

    class TestExtractUrls:
        """Тесты для метода extract_urls."""

        def test_extract_http_url(self):
            """Тест извлечения HTTP URL."""
            text = "Visit http://example.com"
            result = TextParser.extract_urls(text)
            assert result == ["http://example.com"]

        def test_extract_https_url(self):
            """Тест извлечения HTTPS URL."""
            text = "Visit https://example.com/path"
            result = TextParser.extract_urls(text)
            assert result == ["https://example.com/path"]

        def test_extract_multiple_urls(self):
            """Тест извлечения нескольких URL."""
            text = "http://a.com and https://b.com"
            result = TextParser.extract_urls(text)
            assert result == ["http://a.com", "https://b.com"]


class TestDataParser:
    """Тесты для класса DataParser."""

    class TestParseJson:
        """Тесты для метода parse_json."""

        def test_parse_simple_json(self):
            """Тест парсинга простого JSON."""
            text = '{"name": "John"}'
            result = DataParser.parse_json(text)
            assert result == {"name": "John"}

        def test_parse_json_array(self):
            """Тест парсинга JSON массива."""
            text = '[1, 2, 3]'
            result = DataParser.parse_json(text)
            assert result == [1, 2, 3]

        def test_parse_nested_json(self):
            """Тест парсинга вложенного JSON."""
            text = '{"a": {"b": {"c": 1}}}'
            result = DataParser.parse_json(text)
            assert result == {"a": {"b": {"c": 1}}}

        def test_invalid_json_raises_error(self):
            """Тест ошибки при невалидном JSON."""
            with pytest.raises(ParserError) as exc_info:
                DataParser.parse_json("{invalid}")
            assert "Ошибка парсинга JSON" in str(exc_info.value)

    class TestParseIni:
        """Тесты для метода parse_ini."""

        def test_parse_simple_ini(self):
            """Тест парсинга простого INI."""
            text = "[section1]\nkey=value"
            result = DataParser.parse_ini(text)
            assert result == {"section1": {"key": "value"}}

        def test_parse_multiple_sections(self):
            """Тест парсинга INI с несколькими секциями."""
            text = "[section1]\nkey1=value1\n[section2]\nkey2=value2"
            result = DataParser.parse_ini(text)
            assert result == {
                "section1": {"key1": "value1"},
                "section2": {"key2": "value2"}
            }

        def test_ignores_comments(self):
            """Тест что комментарии игнорируются."""
            text = "[section]\n# comment\nkey=value\n; another comment"
            result = DataParser.parse_ini(text)
            assert result == {"section": {"key": "value"}}

        def test_multiple_keys_in_section(self):
            """Тест нескольких ключей в секции."""
            text = "[section]\nkey1=value1\nkey2=value2"
            result = DataParser.parse_ini(text)
            assert result == {"section": {"key1": "value1", "key2": "value2"}}


class TestParseAuto:
    """Тесты для функции parse_auto."""

    def test_auto_detects_json_object(self):
        """Тест автоопределения JSON объекта."""
        text = '{"key": "value"}'
        result = parse_auto(text)
        assert result == {"key": "value"}

    def test_auto_detects_json_array(self):
        """Тест автоопределения JSON массива."""
        text = '[1, 2, 3]'
        result = parse_auto(text)
        assert result == [1, 2, 3]

    def test_auto_detects_ini(self):
        """Тест автоопределения INI формата."""
        text = "[section]\nkey=value"
        result = parse_auto(text)
        assert result == {"section": {"key": "value"}}

    def test_auto_detects_key_value(self):
        """Тест автоопределения формата ключ-значение."""
        text = "name=John\nage=30"
        result = parse_auto(text)
        assert result == {"name": "John", "age": "30"}

    def test_auto_detects_csv(self):
        """Тест автоопределения CSV формата."""
        text = "a,b,c\n1,2,3"
        result = parse_auto(text)
        assert result == {"headers": ["a", "b", "c"], "data": [["1", "2", "3"]]}

    def test_auto_returns_text_as_fallback(self):
        """Тест что текст возвращается как есть при неизвестном формате."""
        text = "just plain text"
        result = parse_auto(text)
        assert result == text
