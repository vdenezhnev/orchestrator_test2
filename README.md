# orchestrator_test2

CLI инструмент для загрузки и парсинга данных из различных форматов.

## Возможности

- Парсинг JSON, CSV, INI и формата ключ-значение
- Автоматическое определение формата данных
- Извлечение чисел, email адресов и URL из текста
- Загрузка данных из файлов или строк
- Вывод результатов в текстовом или JSON формате

## Установка

### Требования

- Python 3.8+

### Шаги установки

1. Клонируйте репозиторий:
```bash
git clone https://github.com/vdenezhnev/orchestrator_test2.git
cd orchestrator_test2
```

2. (Опционально) Создайте виртуальное окружение:
```bash
python -m venv venv
source venv/bin/activate  # Linux/macOS
# или
venv\Scripts\activate  # Windows
```

3. Установите зависимости для разработки:
```bash
pip install -r requirements.txt
```

## Использование

### Команда `parse`

Основная команда для парсинга данных.

```bash
python main.py parse <файл> [опции]
python main.py parse --text "данные" [опции]
```

### Опции

| Опция | Сокращение | Описание |
|-------|------------|----------|
| `--text` | `-t` | Текст для парсинга (вместо файла) |
| `--format` | `-f` | Формат входных данных: `auto`, `json`, `csv`, `kv`, `ini`, `numbers`, `emails`, `urls`, `text` |
| `--output` | `-o` | Файл для сохранения результата |
| `--output-format` | | Формат вывода: `text`, `json` |

### Примеры

#### Парсинг JSON файла
```bash
python main.py parse data.json --format json
```

#### Парсинг конфигурационного INI файла
```bash
python main.py parse config.ini --format ini
```

#### Парсинг CSV файла
```bash
python main.py parse data.csv --format csv
```

#### Парсинг текста в формате ключ-значение
```bash
python main.py parse --text "name=John
age=30" --format kv
```

Вывод:
```
name: John
age: 30
```

#### Извлечение чисел из текста
```bash
python main.py parse --text "Цена: 19.99 руб., скидка 15%" --format numbers
```

Вывод:
```
19.99
15.0
```

#### Извлечение email адресов
```bash
python main.py parse --text "Контакты: john@example.com, support@test.org" --format emails
```

Вывод:
```
john@example.com
support@test.org
```

#### Извлечение URL
```bash
python main.py parse --text "Сайт: https://example.com и http://test.org" --format urls
```

Вывод:
```
https://example.com
http://test.org
```

#### Автоопределение формата
```bash
python main.py parse data.txt --format auto
```

#### Вывод в формате JSON
```bash
python main.py parse config.ini --format ini --output-format json
```

#### Сохранение результата в файл
```bash
python main.py parse data.json -f json -o result.txt
```

## Запуск тестов

Для запуска unit-тестов используйте pytest:

```bash
# Запуск всех тестов
pytest

# Запуск с подробным выводом
pytest -v

# Запуск тестов конкретного модуля
pytest tests/test_loader.py
pytest tests/test_parser.py
pytest tests/test_main.py

# Запуск с отчетом о покрытии
pytest --cov=. --cov-report=term-missing
```

## Структура проекта

```
orchestrator_test2/
├── main.py           # CLI интерфейс
├── loader.py         # Модуль загрузки данных
├── parser.py         # Модуль парсинга данных
├── requirements.txt  # Зависимости
├── README.md         # Документация
└── tests/            # Unit-тесты
    ├── __init__.py
    ├── test_loader.py
    ├── test_parser.py
    └── test_main.py
```

## Модули

### loader.py

Модуль для загрузки данных из файлов:
- `FileLoader.load_text()` - загрузка текстового файла
- `FileLoader.load_json()` - загрузка JSON файла
- `FileLoader.load_lines()` - загрузка файла построчно
- `load_from_string()` - загрузка данных из строки

### parser.py

Модуль для парсинга данных:
- `TextParser.parse_key_value()` - парсинг пар ключ-значение
- `TextParser.parse_csv()` - парсинг CSV
- `TextParser.extract_numbers()` - извлечение чисел
- `TextParser.extract_emails()` - извлечение email
- `TextParser.extract_urls()` - извлечение URL
- `DataParser.parse_json()` - парсинг JSON
- `DataParser.parse_ini()` - парсинг INI
- `parse_auto()` - автоматическое определение формата

## Лицензия

MIT
