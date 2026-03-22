# orchestrator_test2

## Page Loader Module

Модуль загрузки страниц с поддержкой retry механизма и обработки ошибок.

### Установка

```bash
pip install -r requirements.txt
```

### Использование

```python
from src.page_loader import get_page

# Простой запрос
response = get_page("https://example.com")

# Запрос с параметрами и прокси
response = get_page(
    url="https://example.com/api",
    params={"key": "value"},
    proxies={"http": "http://proxy:8080"},
    headers={"User-Agent": "MyApp/1.0"}
)
```

### Функция `get_page`

**Параметры:**
- `url` (str): URL для загрузки
- `params` (dict, optional): Query параметры запроса
- `proxies` (dict, optional): Конфигурация прокси
- `timeout` (float, default=30.0): Таймаут запроса в секундах
- `retry_count` (int, default=3): Количество попыток
- `retry_delay` (float, default=1.0): Базовая задержка между попытками
- `headers` (dict, optional): HTTP заголовки

**Возвращает:**
- `requests.Response` объект при успешном запросе

**Исключения:**
- `RateLimitError`: При превышении лимита запросов (429)
- `ServiceUnavailableError`: При недоступности сервиса (503)
- `RetryExhaustedError`: При исчерпании всех попыток
- `PageLoaderError`: Базовое исключение для других ошибок

### Тестирование

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```