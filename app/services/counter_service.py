"""
Counter service - Business logic cho Counter
"""

from typing import List, Optional
from app.models.counter import Counter
from app.services.base_service import BaseService


class CounterService(BaseService):
    """Service cho Counter operations"""
    
    def __init__(self):
        super().__init__(Counter, "Counter")
    
    async def get_by_category(self, category_id: int) -> List[Counter]:
        """Lấy quầy theo danh mục"""
        query = """
            SELECT c.*, cat.CategoryName
            FROM Counter c
            JOIN Category cat ON c.CategoryID = cat.CategoryID
            WHERE c.CategoryID = %s AND c.IsActive = TRUE
            ORDER BY c.CounterName
        """
        results = await self._execute_query(query, (category_id,))
        return [Counter.from_dict(row) for row in results]
    
    async def create_counter(
        self,
        counter_name: str,
        location: str,
        category_id: int
    ) -> Counter:
        """Tạo quầy mới"""
        data = {
            "CounterName": counter_name,
            "Location": location,
            "CategoryID": category_id,
            "IsActive": True
        }
        return await self.create(data)
