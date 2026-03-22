# orchestrator_test2

HTML-парсер для извлечения данных о товарах с веб-страниц.

## Возможности

- Извлечение названия, цены, рейтинга, количества отзывов, ссылки на товар и изображения
- Pydantic модели `Product` и `PageResult` с валидацией данных
- Поддержка различных форматов цен (европейский, американский)
- Парсинг рейтинга из различных форматов (числа, дроби, проценты)
- Автоматическое определение элементов товаров на странице

## Установка

```bash
pip install -r requirements.txt
```

## Использование

```python
from src.parser import parse_products, ProductParser
from src.models import Product, PageResult

# Простой способ
html = "<html>...</html>"
result = parse_products(html, base_url="https://example.com")

for product in result.products:
    print(f"Название: {product.name}")
    print(f"Цена: {product.price} {product.currency}")
    print(f"Рейтинг: {product.rating}")
    print(f"Отзывы: {product.reviews_count}")

# Или через класс парсера
parser = ProductParser(base_url="https://example.com")
result = parser.parse_html(html)
```

## Модели

### Product

| Поле | Тип | Описание |
|------|-----|----------|
| name | str | Название товара |
| price | Decimal | Цена товара |
| currency | str | Валюта (по умолчанию USD) |
| rating | float | Рейтинг (0-5) |
| reviews_count | int | Количество отзывов |
| url | HttpUrl | Ссылка на товар |
| image_url | HttpUrl | Ссылка на изображение |

### PageResult

| Поле | Тип | Описание |
|------|-----|----------|
| products | list[Product] | Список товаров |
| page_url | HttpUrl | URL страницы |
| total_products | int | Количество товаров |
| page_number | int | Номер страницы |
| has_next_page | bool | Есть ли следующая страница |

## Тесты

```bash
python3 -m pytest tests/ -v
```