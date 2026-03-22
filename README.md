# orchestrator_test2

Модуль для сохранения и экспорта данных в различные форматы: CSV, JSON и PostgreSQL.

## Возможности

- **save_to_csv(data, path)** — сохранение данных в CSV файл
- **save_to_json(data, path)** — сохранение данных в JSON файл  
- **Опциональный модуль PostgreSQL** — запись данных в базу через SQLAlchemy
- **CLI интерфейс** — экспорт через командную строку с аргументом `--format`

## Установка

### Базовая установка (CSV и JSON)

```bash
pip install -e .
```

### С поддержкой PostgreSQL

```bash
pip install -e ".[postgres]"
```

### Для разработки

```bash
pip install -e ".[dev]"
```

## Использование

### Программный API

```python
from orchestrator_test2 import save_to_csv, save_to_json

# Данные для экспорта
data = [
    {"name": "Alice", "age": 30, "city": "Moscow"},
    {"name": "Bob", "age": 25, "city": "SPb"},
]

# Сохранение в CSV
save_to_csv(data, "output.csv")

# Сохранение в JSON
save_to_json(data, "output.json")
```

### Работа с PostgreSQL

```python
from orchestrator_test2.db import create_db_engine, save_to_postgres

# Создание подключения
engine = create_db_engine(
    host="localhost",
    port=5432,
    database="mydb",
    user="postgres",
    password="secret"
)

# Сохранение данных
data = [{"name": "Alice", "value": 100}]
rows_inserted = save_to_postgres(data, "results", engine)
```

### CLI интерфейс

```bash
# Экспорт в CSV
orchestrator-export --input data.json --output result.csv --format csv

# Экспорт в JSON
orchestrator-export --input data.json --output result.json --format json

# Экспорт в PostgreSQL
orchestrator-export --input data.json --format postgres \
    --db-host localhost \
    --db-name mydb \
    --db-user postgres \
    --db-password secret \
    --table results
```

### CLI аргументы

| Аргумент | Описание |
|----------|----------|
| `--input, -i` | Путь к входному JSON файлу (обязательный) |
| `--output, -o` | Путь к выходному файлу (для csv и json) |
| `--format, -f` | Формат вывода: `csv`, `json`, `postgres` (по умолчанию: json) |
| `--db-host` | Хост базы данных (по умолчанию: localhost) |
| `--db-port` | Порт базы данных (по умолчанию: 5432) |
| `--db-name` | Имя базы данных (по умолчанию: postgres) |
| `--db-user` | Пользователь БД (по умолчанию: postgres) |
| `--db-password` | Пароль БД |
| `--db-connection-string` | Полная строка подключения |
| `--table` | Имя таблицы для PostgreSQL |
| `--if-exists` | Действие при существующей таблице: `append`, `replace`, `fail` |

## Запуск тестов

```bash
pip install -e ".[dev]"
pytest
```

## Структура проекта

```
orchestrator_test2/
├── src/
│   └── orchestrator_test2/
│       ├── __init__.py      # Экспорт публичного API
│       ├── __main__.py      # Точка входа для python -m
│       ├── cli.py           # CLI интерфейс
│       ├── export.py        # save_to_csv, save_to_json
│       └── db.py            # PostgreSQL модуль
├── tests/
│   ├── test_export.py       # Тесты экспорта
│   └── test_cli.py          # Тесты CLI
├── pyproject.toml           # Конфигурация проекта
├── requirements.txt         # Базовые зависимости
├── requirements-postgres.txt # Зависимости PostgreSQL
└── requirements-dev.txt     # Зависимости для разработки
```

## Лицензия

MIT
