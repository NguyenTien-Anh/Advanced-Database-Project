"""
Category service - Business logic cho Category
"""

from typing import List, Optional
from app.models.category import Category
from app.services.base_service import BaseService


class CategoryService(BaseService):
    """Service cho Category operations"""
    
    def __init__(self):
        super().__init__(Category, "Category")
    
    async def create_category(
        self,
        category_name: str,
        description: Optional[str] = None,
        low_stock_threshold: int = 10,
        expiry_days_threshold: int = 7,
        discount_percentage: float = 0.0
    ) -> Category:
        """Tạo danh mục mới"""
        data = {
            "CategoryName": category_name,
            "Description": description,
            "LowStockThreshold": low_stock_threshold,
            "ExpiryDaysThreshold": expiry_days_threshold,
            "DiscountPercentage": discount_percentage
        }
        return await self.create(data)
