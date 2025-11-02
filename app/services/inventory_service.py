"""
Inventory service - Business logic cho Inventory
"""

from typing import List, Optional
from app.models.inventory import Inventory
from app.services.base_service import BaseService


class InventoryService(BaseService):
    """Service cho Inventory operations"""
    
    def __init__(self):
        super().__init__(Inventory, "Inventory")
    
    async def get_all(self, limit: Optional[int] = None, offset: int = 0) -> List[dict]:
        """Lấy tất cả tồn kho với thông tin sản phẩm"""
        query = """
            SELECT 
                i.ProductID as product_id,
                i.WarehouseID as warehouse_id,
                i.Quantity as quantity,
                i.LastUpdated as last_updated,
                p.ProductName as product_name,
                w.WarehouseName as warehouse_name,
                w.Location as warehouse_location
            FROM Inventory i
            JOIN Product p ON i.ProductID = p.ProductID
            JOIN Warehouse w ON i.WarehouseID = w.WarehouseID
            WHERE p.IsActive = TRUE
            ORDER BY i.ProductID, i.WarehouseID
        """
        
        if limit:
            query += f" LIMIT {limit} OFFSET {offset}"
        
        results = await self._execute_query(query)
        return results
    
    async def get_product_inventory(self, product_id: int) -> List[Inventory]:
        """Lấy tồn kho của sản phẩm"""
        query = """
            SELECT i.*, w.WarehouseName, w.Location
            FROM Inventory i
            JOIN Warehouse w ON i.WarehouseID = w.WarehouseID
            WHERE i.ProductID = %s
            ORDER BY i.Quantity DESC
        """
        results = await self._execute_query(query, (product_id,))
        return [Inventory.from_dict(row) for row in results]
    
    async def get_warehouse_inventory(self, warehouse_id: int) -> List[Inventory]:
        """Lấy tồn kho trong kho"""
        query = """
            SELECT i.*, p.ProductName, p.SellingPrice
            FROM Inventory i
            JOIN Product p ON i.ProductID = p.ProductID
            WHERE i.WarehouseID = %s AND p.IsActive = TRUE
            ORDER BY i.Quantity DESC
        """
        results = await self._execute_query(query, (warehouse_id,))
        return [Inventory.from_dict(row) for row in results]
    
    async def get_total_product_quantity(self, product_id: int) -> int:
        """Lấy tổng số lượng sản phẩm trong tất cả kho"""
        query = "SELECT COALESCE(SUM(Quantity), 0) as total FROM Inventory WHERE ProductID = %s"
        result = await self._execute_scalar(query, (product_id,))
        return result or 0
    
    async def update_quantity(self, product_id: int, warehouse_id: int, quantity: int) -> bool:
        """Cập nhật số lượng tồn kho"""
        if quantity < 0:
            return False
        
        # Kiểm tra xem record đã tồn tại chưa
        existing = await self._execute_one(
            "SELECT * FROM Inventory WHERE ProductID = %s AND WarehouseID = %s",
            (product_id, warehouse_id)
        )
        
        if existing:
            # Cập nhật
            query = """
                UPDATE Inventory 
                SET Quantity = %s 
                WHERE ProductID = %s AND WarehouseID = %s
            """
            await self._execute_query(query, (quantity, product_id, warehouse_id), fetch=False)
        else:
            # Tạo mới
            query = """
                INSERT INTO Inventory (ProductID, WarehouseID, Quantity)
                VALUES (%s, %s, %s)
            """
            await self._execute_query(query, (product_id, warehouse_id, quantity), fetch=False)
        
        return True
    
    async def add_stock(self, product_id: int, warehouse_id: int, quantity: int) -> bool:
        """Thêm hàng vào kho"""
        if quantity <= 0:
            return False
        
        # Lấy số lượng hiện tại
        current = await self._execute_one(
            "SELECT Quantity FROM Inventory WHERE ProductID = %s AND WarehouseID = %s",
            (product_id, warehouse_id)
        )
        
        current_qty = current["Quantity"] if current else 0
        new_qty = current_qty + quantity
        
        return await self.update_quantity(product_id, warehouse_id, new_qty)
    
    async def remove_stock(self, product_id: int, warehouse_id: int, quantity: int) -> bool:
        """Lấy hàng ra khỏi kho"""
        if quantity <= 0:
            return False
        
        # Lấy số lượng hiện tại
        current = await self._execute_one(
            "SELECT Quantity FROM Inventory WHERE ProductID = %s AND WarehouseID = %s",
            (product_id, warehouse_id)
        )
        
        if not current:
            return False
        
        current_qty = current["Quantity"]
        if current_qty < quantity:
            return False  # Không đủ hàng
        
        new_qty = current_qty - quantity
        return await self.update_quantity(product_id, warehouse_id, new_qty)
    
    async def get_low_stock_products(self, threshold: int = 10) -> List[dict]:
        """Lấy sản phẩm sắp hết trong kho"""
        query = """
            SELECT 
                i.ProductID,
                p.ProductName,
                SUM(i.Quantity) as TotalQuantity,
                GROUP_CONCAT(CONCAT(w.WarehouseName, ':', i.Quantity) SEPARATOR ', ') as WarehouseDetails
            FROM Inventory i
            JOIN Product p ON i.ProductID = p.ProductID
            JOIN Warehouse w ON i.WarehouseID = w.WarehouseID
            WHERE p.IsActive = TRUE
            GROUP BY i.ProductID, p.ProductName
            HAVING TotalQuantity <= %s
            ORDER BY TotalQuantity ASC
        """
        results = await self._execute_query(query, (threshold,))
        return results
