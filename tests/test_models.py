"""
Tests for Pydantic models.
"""

import pytest
from decimal import Decimal
from pydantic import ValidationError

from src.models import Product, PageResult


class TestProduct:
    """Tests for Product model."""
    
    def test_valid_product(self):
        """Test creating a valid product."""
        product = Product(
            name="Test Product",
            price=Decimal("29.99"),
            rating=4.5,
            reviews_count=100
        )
        assert product.name == "Test Product"
        assert product.price == Decimal("29.99")
        assert product.rating == 4.5
        assert product.reviews_count == 100
    
    def test_product_name_cleaning(self):
        """Test that product name is cleaned of extra whitespace."""
        product = Product(
            name="  Product   with   spaces  ",
            price=10.0
        )
        assert product.name == "Product with spaces"
    
    def test_product_price_from_string(self):
        """Test parsing price from string."""
        product = Product(name="Test", price="$29.99")
        assert product.price == Decimal("29.99")
        
        product2 = Product(name="Test", price="1,299.00")
        assert product2.price == Decimal("1299.00")
    
    def test_product_price_with_european_format(self):
        """Test parsing price with European format (comma as decimal)."""
        product = Product(name="Test", price="29,99")
        assert product.price == Decimal("29.99")
    
    def test_product_rating_from_string(self):
        """Test parsing rating from string."""
        product = Product(name="Test", price=10, rating="4.5")
        assert product.rating == 4.5
    
    def test_product_rating_from_fraction(self):
        """Test parsing rating from fraction format (e.g., 4/5)."""
        product = Product(name="Test", price=10, rating="4/5")
        assert product.rating == 4.0
    
    def test_product_rating_capped_at_5(self):
        """Test that rating above 5 is capped."""
        product = Product(name="Test", price=10, rating=6.5)
        assert product.rating == 5.0
    
    def test_product_rating_minimum_zero(self):
        """Test that negative rating is clamped to 0."""
        product = Product(name="Test", price=10, rating=-1.0)
        assert product.rating == 0.0
    
    def test_product_reviews_from_string(self):
        """Test parsing reviews count from string."""
        product = Product(name="Test", price=10, reviews_count="1,234 reviews")
        assert product.reviews_count == 1234
    
    def test_product_with_urls(self):
        """Test product with URL fields."""
        product = Product(
            name="Test",
            price=10,
            url="https://example.com/product/123",
            image_url="https://example.com/images/product.jpg"
        )
        assert str(product.url) == "https://example.com/product/123"
        assert str(product.image_url) == "https://example.com/images/product.jpg"
    
    def test_product_invalid_empty_name(self):
        """Test that empty name raises validation error."""
        with pytest.raises(ValidationError):
            Product(name="", price=10)
    
    def test_product_invalid_negative_price(self):
        """Test that negative price raises validation error."""
        with pytest.raises(ValidationError):
            Product(name="Test", price=-10)
    
    def test_product_optional_fields(self):
        """Test that optional fields can be None."""
        product = Product(name="Test", price=10)
        assert product.rating is None
        assert product.reviews_count is None
        assert product.url is None
        assert product.image_url is None
    
    def test_product_default_currency(self):
        """Test default currency is USD."""
        product = Product(name="Test", price=10)
        assert product.currency == "USD"


class TestPageResult:
    """Tests for PageResult model."""
    
    def test_empty_page_result(self):
        """Test creating empty page result."""
        result = PageResult()
        assert result.products == []
        assert result.total_products == 0
        assert result.page_number == 1
        assert result.has_next_page is False
    
    def test_page_result_with_products(self):
        """Test page result with products."""
        products = [
            Product(name="Product 1", price=10),
            Product(name="Product 2", price=20),
        ]
        result = PageResult(products=products)
        assert len(result.products) == 2
        assert result.total_products == 2
    
    def test_page_result_auto_total(self):
        """Test that total_products is auto-set from products list."""
        products = [
            Product(name="Product 1", price=10),
            Product(name="Product 2", price=20),
            Product(name="Product 3", price=30),
        ]
        result = PageResult(products=products)
        assert result.total_products == 3
    
    def test_page_result_with_url(self):
        """Test page result with URL."""
        result = PageResult(page_url="https://example.com/products")
        assert str(result.page_url) == "https://example.com/products"
    
    def test_page_result_pagination(self):
        """Test page result pagination fields."""
        result = PageResult(page_number=2, has_next_page=True)
        assert result.page_number == 2
        assert result.has_next_page is True
    
    def test_page_result_len(self):
        """Test __len__ returns number of products."""
        products = [
            Product(name="Product 1", price=10),
            Product(name="Product 2", price=20),
        ]
        result = PageResult(products=products)
        assert len(result) == 2
    
    def test_page_result_iteration(self):
        """Test iteration over products."""
        products = [
            Product(name="Product 1", price=10),
            Product(name="Product 2", price=20),
        ]
        result = PageResult(products=products)
        names = [p.name for p in result]
        assert names == ["Product 1", "Product 2"]
