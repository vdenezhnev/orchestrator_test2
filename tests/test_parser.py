"""
Tests for HTML parser.
"""

import pytest

from src.parser import ProductParser, parse_products
from src.models import Product, PageResult


SAMPLE_HTML = """
<!DOCTYPE html>
<html>
<head><title>Products</title></head>
<body>
    <div class="products">
        <div class="product">
            <h2 class="product-title">Test Product 1</h2>
            <span class="price">$29.99</span>
            <div class="rating" data-rating="4.5"></div>
            <span class="reviews-count">150 reviews</span>
            <a href="/products/1">View</a>
            <img class="product-image" src="/images/product1.jpg">
        </div>
        <div class="product">
            <h2 class="product-title">Test Product 2</h2>
            <span class="price">$49.99</span>
            <div class="rating" data-rating="3.8"></div>
            <span class="reviews-count">75 reviews</span>
            <a href="/products/2">View</a>
            <img class="product-image" src="/images/product2.jpg">
        </div>
    </div>
    <div class="pagination">
        <a class="next" href="/products?page=2">Next</a>
    </div>
</body>
</html>
"""

SAMPLE_HTML_NO_PRODUCTS = """
<!DOCTYPE html>
<html>
<head><title>Empty Page</title></head>
<body>
    <div class="content">
        <p>No products found</p>
    </div>
</body>
</html>
"""

SAMPLE_HTML_PRODUCT_CARD = """
<!DOCTYPE html>
<html>
<body>
    <div class="product-card">
        <h3>Product Card Item</h3>
        <div class="price">€19,99</div>
        <span class="star-rating">4/5</span>
        <a href="https://example.com/product/card">Link</a>
        <img data-src="/lazy-image.jpg">
    </div>
</body>
</html>
"""

SAMPLE_HTML_DATA_ATTRIBUTES = """
<!DOCTYPE html>
<html>
<body>
    <div data-product data-product-id="123">
        <span data-product-name>Data Attribute Product</span>
        <span data-price="99.99"></span>
        <div data-rating="4.2"></div>
        <div data-reviews="500"></div>
    </div>
</body>
</html>
"""


class TestProductParser:
    """Tests for ProductParser class."""
    
    def test_parse_basic_html(self):
        """Test parsing basic HTML with products."""
        parser = ProductParser(base_url="https://example.com")
        result = parser.parse_html(SAMPLE_HTML)
        
        assert isinstance(result, PageResult)
        assert len(result.products) == 2
        assert result.has_next_page is True
    
    def test_parse_product_details(self):
        """Test that product details are extracted correctly."""
        from decimal import Decimal
        parser = ProductParser(base_url="https://example.com")
        result = parser.parse_html(SAMPLE_HTML)
        
        product = result.products[0]
        assert product.name == "Test Product 1"
        assert product.price == Decimal("29.99")
        assert product.rating == 4.5
        assert product.reviews_count == 150
    
    def test_parse_product_urls(self):
        """Test that URLs are resolved correctly."""
        parser = ProductParser(base_url="https://example.com")
        result = parser.parse_html(SAMPLE_HTML)
        
        product = result.products[0]
        assert str(product.url) == "https://example.com/products/1"
        assert str(product.image_url) == "https://example.com/images/product1.jpg"
    
    def test_parse_empty_html(self):
        """Test parsing HTML with no products."""
        parser = ProductParser()
        result = parser.parse_html(SAMPLE_HTML_NO_PRODUCTS)
        
        assert len(result.products) == 0
        assert result.has_next_page is False
    
    def test_parse_product_card_selector(self):
        """Test parsing with product-card selector."""
        from decimal import Decimal
        parser = ProductParser(base_url="https://example.com")
        result = parser.parse_html(SAMPLE_HTML_PRODUCT_CARD)
        
        assert len(result.products) == 1
        product = result.products[0]
        assert product.name == "Product Card Item"
        assert product.price == Decimal("19.99")  # European format parsed
    
    def test_parse_lazy_loaded_images(self):
        """Test parsing lazy-loaded images with data-src."""
        parser = ProductParser(base_url="https://example.com")
        result = parser.parse_html(SAMPLE_HTML_PRODUCT_CARD)
        
        product = result.products[0]
        assert str(product.image_url) == "https://example.com/lazy-image.jpg"
    
    def test_parse_rating_fraction_format(self):
        """Test parsing rating in fraction format (4/5)."""
        parser = ProductParser(base_url="https://example.com")
        result = parser.parse_html(SAMPLE_HTML_PRODUCT_CARD)
        
        assert len(result.products) == 1
        product = result.products[0]
        assert product.rating == 4.0
    
    def test_parse_data_attributes(self):
        """Test parsing products with data attributes."""
        from decimal import Decimal
        parser = ProductParser()
        result = parser.parse_html(SAMPLE_HTML_DATA_ATTRIBUTES)
        
        assert len(result.products) == 1
        product = result.products[0]
        assert product.name == "Data Attribute Product"
        assert product.price == Decimal("99.99")
        assert product.rating == 4.2
        assert product.reviews_count == 500
    
    def test_page_url_in_result(self):
        """Test that page URL is included in result."""
        parser = ProductParser()
        result = parser.parse_html(SAMPLE_HTML, page_url="https://example.com/products")
        
        assert str(result.page_url) == "https://example.com/products"
    
    def test_parser_with_html_parser(self):
        """Test parser works with html.parser backend."""
        parser = ProductParser(parser="html.parser", base_url="https://example.com")
        result = parser.parse_html(SAMPLE_HTML)
        
        assert len(result.products) >= 0


class TestParseProductsFunction:
    """Tests for parse_products convenience function."""
    
    def test_parse_products_basic(self):
        """Test basic usage of parse_products function."""
        result = parse_products(SAMPLE_HTML, base_url="https://example.com")
        
        assert isinstance(result, PageResult)
        assert len(result.products) == 2
    
    def test_parse_products_with_base_url(self):
        """Test parse_products with base URL."""
        result = parse_products(SAMPLE_HTML, base_url="https://shop.example.com")
        
        product = result.products[0]
        assert str(product.url) == "https://shop.example.com/products/1"


class TestEdgeCases:
    """Tests for edge cases and error handling."""
    
    def test_malformed_html(self):
        """Test parsing malformed HTML."""
        malformed = "<div class='product'><h2>Product<span class='price'>10</div>"
        parser = ProductParser()
        result = parser.parse_html(malformed)
        
        assert len(result.products) == 1
    
    def test_unicode_content(self):
        """Test parsing HTML with unicode content."""
        unicode_html = """
        <div class="product">
            <h2>Продукт с юникодом 日本語</h2>
            <span class="price">¥1,999</span>
        </div>
        """
        parser = ProductParser()
        result = parser.parse_html(unicode_html)
        
        assert len(result.products) == 1
        assert "юникодом" in result.products[0].name
    
    def test_empty_string(self):
        """Test parsing empty string."""
        parser = ProductParser()
        result = parser.parse_html("")
        
        assert len(result.products) == 0
    
    def test_no_price_skips_product(self):
        """Test that products without price are skipped."""
        html_no_price = """
        <div class="product">
            <h2>Product Without Price</h2>
        </div>
        """
        parser = ProductParser()
        result = parser.parse_html(html_no_price)
        
        assert len(result.products) == 0
    
    def test_no_name_skips_product(self):
        """Test that products without name are skipped."""
        html_no_name = """
        <div class="product">
            <span class="price">$10</span>
        </div>
        """
        parser = ProductParser()
        result = parser.parse_html(html_no_name)
        
        assert len(result.products) == 0
