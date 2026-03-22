"""
Pydantic models for product data extraction from HTML.
"""

from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, Field, HttpUrl, field_validator, model_validator


class Product(BaseModel):
    """Model representing a product extracted from HTML."""
    
    name: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="Product name/title"
    )
    price: Decimal = Field(
        ...,
        ge=0,
        description="Product price"
    )
    currency: str = Field(
        default="USD",
        max_length=10,
        description="Currency code"
    )
    rating: Optional[float] = Field(
        default=None,
        description="Product rating (0-5 scale)"
    )
    reviews_count: Optional[int] = Field(
        default=None,
        ge=0,
        description="Number of product reviews"
    )
    url: Optional[HttpUrl] = Field(
        default=None,
        description="Product page URL"
    )
    image_url: Optional[HttpUrl] = Field(
        default=None,
        description="Product image URL"
    )
    
    @field_validator('name', mode='before')
    @classmethod
    def clean_name(cls, v: str) -> str:
        """Clean and normalize product name."""
        if isinstance(v, str):
            return ' '.join(v.strip().split())
        return v
    
    @field_validator('price', mode='before')
    @classmethod
    def parse_price(cls, v) -> Decimal:
        """Parse price from various formats."""
        if isinstance(v, (int, float, Decimal)):
            return Decimal(str(v))
        if isinstance(v, str):
            cleaned = v.replace(' ', '')
            digits_only = ''.join(c for c in cleaned if c.isdigit() or c in '.,')
            
            if ',' in digits_only and '.' in digits_only:
                if digits_only.rfind(',') > digits_only.rfind('.'):
                    digits_only = digits_only.replace('.', '').replace(',', '.')
                else:
                    digits_only = digits_only.replace(',', '')
            elif ',' in digits_only:
                parts = digits_only.split(',')
                if len(parts) == 2 and len(parts[1]) <= 2:
                    digits_only = digits_only.replace(',', '.')
                else:
                    digits_only = digits_only.replace(',', '')
            
            final = ''.join(c for c in digits_only if c.isdigit() or c == '.')
            if final:
                return Decimal(final)
            raise ValueError(f"Cannot parse price from: {v}")
        return v
    
    @field_validator('rating', mode='before')
    @classmethod
    def parse_rating(cls, v) -> Optional[float]:
        """Parse rating from various formats and clamp to 0-5 range."""
        if v is None:
            return None
        
        rating_value = None
        if isinstance(v, (int, float)):
            rating_value = float(v)
        elif isinstance(v, str):
            cleaned = v.replace(',', '.').strip()
            parts = cleaned.split('/')
            if len(parts) == 2:
                try:
                    rating_value = float(parts[0]) / float(parts[1]) * 5
                except (ValueError, ZeroDivisionError):
                    pass
            if rating_value is None:
                cleaned = ''.join(c for c in cleaned if c.isdigit() or c == '.')
                if cleaned:
                    rating_value = float(cleaned)
        
        if rating_value is not None:
            return max(0.0, min(5.0, rating_value))
        return None
    
    @field_validator('reviews_count', mode='before')
    @classmethod
    def parse_reviews_count(cls, v) -> Optional[int]:
        """Parse reviews count from various formats."""
        if v is None:
            return None
        if isinstance(v, int):
            return v
        if isinstance(v, str):
            cleaned = ''.join(c for c in v if c.isdigit())
            if cleaned:
                return int(cleaned)
        return None
    


class PageResult(BaseModel):
    """Model representing parsed page results."""
    
    products: list[Product] = Field(
        default_factory=list,
        description="List of products extracted from the page"
    )
    page_url: Optional[HttpUrl] = Field(
        default=None,
        description="URL of the parsed page"
    )
    total_products: int = Field(
        default=0,
        ge=0,
        description="Total number of products found"
    )
    page_number: int = Field(
        default=1,
        ge=1,
        description="Current page number"
    )
    has_next_page: bool = Field(
        default=False,
        description="Whether there is a next page"
    )
    
    @model_validator(mode='after')
    def set_total_products(self):
        """Auto-set total_products if not provided."""
        if self.total_products == 0 and self.products:
            self.total_products = len(self.products)
        return self
    
    def __len__(self) -> int:
        """Return the number of products."""
        return len(self.products)
    
    def __iter__(self):
        """Iterate over products."""
        return iter(self.products)
