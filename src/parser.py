"""
HTML parser for extracting product data using BeautifulSoup4.
"""

from typing import Optional
from urllib.parse import urljoin

from bs4 import BeautifulSoup, Tag

from .models import Product, PageResult


class ProductParser:
    """Parser for extracting product data from HTML pages."""
    
    PRODUCT_SELECTORS = [
        'div.product',
        'div.product-card',
        'div.product-item',
        'article.product',
        'li.product',
        'div[data-product]',
        'div[data-product-id]',
        '.product-tile',
        '.product-container',
    ]
    
    NAME_SELECTORS = [
        'h1.product-title',
        'h2.product-title',
        '.product-name',
        '.product-title',
        'h1',
        'h2',
        'h3',
        '[data-product-name]',
        '.title',
        '.name',
        'a.product-link',
    ]
    
    PRICE_SELECTORS = [
        '.price',
        '.product-price',
        '.current-price',
        '.sale-price',
        '[data-price]',
        '.price-current',
        '.price-value',
        'span.price',
        '.amount',
    ]
    
    RATING_SELECTORS = [
        '.rating',
        '.product-rating',
        '.star-rating',
        '[data-rating]',
        '.review-rating',
        '.stars',
        '.rating-value',
    ]
    
    REVIEWS_SELECTORS = [
        '.reviews-count',
        '.review-count',
        '.num-reviews',
        '[data-reviews]',
        '.rating-count',
        '.reviews',
    ]
    
    IMAGE_SELECTORS = [
        'img.product-image',
        'img.product-img',
        '.product-image img',
        '.product-img img',
        'img[data-product-image]',
        '.image img',
        'img',
    ]
    
    LINK_SELECTORS = [
        'a.product-link',
        'a.product-url',
        '.product-name a',
        '.product-title a',
        'h2 a',
        'h3 a',
        'a',
    ]
    
    PAGINATION_SELECTORS = [
        '.pagination .next',
        '.pagination-next',
        'a.next-page',
        '.next a',
        'a[rel="next"]',
        '.page-next',
    ]
    
    def __init__(self, base_url: Optional[str] = None, parser: str = "lxml"):
        """
        Initialize the parser.
        
        Args:
            base_url: Base URL for resolving relative URLs
            parser: BeautifulSoup parser to use ('lxml', 'html.parser', etc.)
        """
        self.base_url = base_url
        self.parser = parser
    
    def parse_html(self, html: str, page_url: Optional[str] = None) -> PageResult:
        """
        Parse HTML and extract product data.
        
        Args:
            html: HTML content to parse
            page_url: URL of the page being parsed
            
        Returns:
            PageResult with extracted products
        """
        soup = BeautifulSoup(html, self.parser)
        products = []
        
        product_elements = self._find_product_elements(soup)
        
        for element in product_elements:
            product = self._parse_product_element(element)
            if product:
                products.append(product)
        
        has_next = self._has_next_page(soup)
        
        return PageResult(
            products=products,
            page_url=page_url,
            total_products=len(products),
            has_next_page=has_next
        )
    
    def _find_product_elements(self, soup: BeautifulSoup) -> list[Tag]:
        """Find all product container elements in the page."""
        for selector in self.PRODUCT_SELECTORS:
            elements = soup.select(selector)
            if elements:
                return elements
        return []
    
    def _parse_product_element(self, element: Tag) -> Optional[Product]:
        """Parse a single product element and extract data."""
        name = self._extract_name(element)
        if not name:
            return None
        
        price = self._extract_price(element)
        if price is None:
            return None
        
        rating = self._extract_rating(element)
        reviews_count = self._extract_reviews_count(element)
        url = self._extract_url(element)
        image_url = self._extract_image_url(element)
        
        try:
            return Product(
                name=name,
                price=price,
                rating=rating,
                reviews_count=reviews_count,
                url=url,
                image_url=image_url
            )
        except Exception:
            return None
    
    def _extract_name(self, element: Tag) -> Optional[str]:
        """Extract product name from element."""
        for selector in self.NAME_SELECTORS:
            name_el = element.select_one(selector)
            if name_el:
                text = name_el.get_text(strip=True)
                if text:
                    return text
        return None
    
    def _extract_price(self, element: Tag) -> Optional[str]:
        """Extract product price from element."""
        for selector in self.PRICE_SELECTORS:
            price_el = element.select_one(selector)
            if price_el:
                if price_el.has_attr('data-price'):
                    return price_el['data-price']
                text = price_el.get_text(strip=True)
                if text:
                    return text
        return None
    
    def _extract_rating(self, element: Tag) -> Optional[str]:
        """Extract product rating from element."""
        for selector in self.RATING_SELECTORS:
            rating_el = element.select_one(selector)
            if rating_el:
                if rating_el.has_attr('data-rating'):
                    return rating_el['data-rating']
                if rating_el.has_attr('data-score'):
                    return rating_el['data-score']
                style = rating_el.get('style', '')
                if 'width:' in style:
                    import re
                    match = re.search(r'width:\s*([\d.]+)%', style)
                    if match:
                        percent = float(match.group(1))
                        return str(percent / 100 * 5)
                text = rating_el.get_text(strip=True)
                if text:
                    return text
        return None
    
    def _extract_reviews_count(self, element: Tag) -> Optional[str]:
        """Extract reviews count from element."""
        for selector in self.REVIEWS_SELECTORS:
            reviews_el = element.select_one(selector)
            if reviews_el:
                if reviews_el.has_attr('data-reviews'):
                    return reviews_el['data-reviews']
                if reviews_el.has_attr('data-count'):
                    return reviews_el['data-count']
                text = reviews_el.get_text(strip=True)
                if text:
                    return text
        return None
    
    def _extract_url(self, element: Tag) -> Optional[str]:
        """Extract product URL from element."""
        for selector in self.LINK_SELECTORS:
            link_el = element.select_one(selector)
            if link_el and link_el.has_attr('href'):
                href = link_el['href']
                if self.base_url:
                    return urljoin(self.base_url, href)
                return href
        return None
    
    def _extract_image_url(self, element: Tag) -> Optional[str]:
        """Extract product image URL from element."""
        for selector in self.IMAGE_SELECTORS:
            img_el = element.select_one(selector)
            if img_el:
                for attr in ['src', 'data-src', 'data-lazy-src', 'data-original']:
                    if img_el.has_attr(attr):
                        img_url = img_el[attr]
                        if img_url and not img_url.startswith('data:'):
                            if self.base_url:
                                return urljoin(self.base_url, img_url)
                            return img_url
        return None
    
    def _has_next_page(self, soup: BeautifulSoup) -> bool:
        """Check if there is a next page."""
        for selector in self.PAGINATION_SELECTORS:
            next_el = soup.select_one(selector)
            if next_el:
                return True
        return False


def parse_products(html: str, base_url: Optional[str] = None) -> PageResult:
    """
    Convenience function to parse products from HTML.
    
    Args:
        html: HTML content to parse
        base_url: Base URL for resolving relative URLs
        
    Returns:
        PageResult with extracted products
    """
    parser = ProductParser(base_url=base_url)
    return parser.parse_html(html, page_url=base_url)
