"""
Warehouse service - Business logic cho Warehouse
"""

from typing import List, Optional
from app.models.warehouse import Warehouse
from app.services.base_service import BaseService


class WarehouseService(BaseService):
    """Service cho Warehouse operations"""
    
    def __init__(self):
        super().__init__(Warehouse, "Warehouse")
    
    async def create_warehouse(
        self,
        warehouse_name: str,
        location: str,
        capacity: int = 10000
    ) -> Warehouse:
        """Tạo kho mới"""
        data = {
            "WarehouseName": warehouse_name,
            "Location": location,
            "Capacity": capacity
        }
        return await self.create(data)
