"""
Supplier service - Business logic cho Supplier
"""

from typing import List, Optional
from app.models.supplier import Supplier
from app.services.base_service import BaseService


class SupplierService(BaseService):
    """Service cho Supplier operations"""
    
    def __init__(self):
        super().__init__(Supplier, "Supplier")
    
    async def create_supplier(
        self,
        supplier_name: str,
        contact_person: Optional[str] = None,
        phone: Optional[str] = None,
        email: Optional[str] = None,
        address: Optional[str] = None
    ) -> Supplier:
        """Tạo nhà cung cấp mới"""
        data = {
            "SupplierName": supplier_name,
            "ContactPerson": contact_person,
            "Phone": phone,
            "Email": email,
            "Address": address,
            "TotalRevenue": 0.0
        }
        return await self.create(data)
    
    async def get_supplier_ranking(self) -> List[dict]:
        """Xếp hạng nhà cung cấp theo doanh thu"""
        query = """
            SELECT 
                s.SupplierID,
                s.SupplierName,
                s.TotalRevenue,
                COUNT(DISTINCT p.ProductID) as TotalProducts,
                RANK() OVER (ORDER BY s.TotalRevenue DESC) as RevenueRank
            FROM Supplier s
            LEFT JOIN Product p ON s.SupplierID = p.SupplierID
            GROUP BY s.SupplierID, s.SupplierName, s.TotalRevenue
            ORDER BY s.TotalRevenue DESC
        """
        results = await self._execute_query(query)
        return results
    
    async def get_supplier_products(self, supplier_id: int) -> List[dict]:
        """Lấy danh sách sản phẩm từ nhà cung cấp"""
        query = """
            SELECT 
                p.ProductID,
                p.ProductName,
                p.UnitPrice,
                p.StockQuantity,
                p.IsActive,
                c.CategoryName
            FROM Product p
            JOIN Category c ON p.CategoryID = c.CategoryID
            WHERE p.SupplierID = %s
            ORDER BY p.ProductName
        """
        results = await self._execute_query(query, (supplier_id,))
        return results
    
    async def get_supplier_stats(self, supplier_id: int) -> dict:
        """Lấy thống kê của nhà cung cấp"""
        # Số sản phẩm
        product_count_query = """
            SELECT COUNT(*) as ProductCount
            FROM Product 
            WHERE SupplierID = %s
        """
        product_result = await self._execute_one(product_count_query, (supplier_id,))
        
        # Doanh thu tháng này và tổng doanh thu từ các đơn hàng
        revenue_query = """
            SELECT 
                COALESCE(SUM(CASE WHEN MONTH(o.OrderDate) = MONTH(CURDATE()) 
                                  AND YEAR(o.OrderDate) = YEAR(CURDATE()) 
                                  THEN od.Subtotal ELSE 0 END), 0) as MonthlyRevenue,
                COALESCE(SUM(od.Subtotal), 0) as TotalRevenue
            FROM OrderDetail od
            JOIN Product p ON od.ProductID = p.ProductID
            JOIN `Order` o ON od.OrderID = o.OrderID
            WHERE p.SupplierID = %s
        """
        revenue_result = await self._execute_one(revenue_query, (supplier_id,))
        
        return {
            "product_count": product_result["ProductCount"] if product_result else 0,
            "monthly_revenue": float(revenue_result["MonthlyRevenue"]) if revenue_result else 0.0,
            "total_revenue": float(revenue_result["TotalRevenue"]) if revenue_result else 0.0
        }
    
    async def get_all_with_stats(self, limit: int = 100, offset: int = 0) -> List[dict]:
        """Lấy tất cả nhà cung cấp kèm thống kê"""
        # Query riêng cho từng supplier để tránh vấn đề với GROUP BY
        suppliers_query = """
            SELECT s.*
            FROM Supplier s
            ORDER BY s.SupplierName
            LIMIT %s OFFSET %s
        """
        suppliers = await self._execute_query(suppliers_query, (limit, offset))
        
        results = []
        for supplier in suppliers:
            supplier_id = supplier["SupplierID"]
            
            # Lấy số sản phẩm
            product_count_query = """
                SELECT COUNT(*) as ProductCount
                FROM Product 
                WHERE SupplierID = %s
            """
            product_result = await self._execute_one(product_count_query, (supplier_id,))
            
            # Lấy doanh thu tháng này
            monthly_revenue_query = """
                SELECT COALESCE(SUM(od.Subtotal), 0) as MonthlyRevenue
                FROM OrderDetail od
                JOIN Product p ON od.ProductID = p.ProductID
                JOIN `Order` o ON od.OrderID = o.OrderID
                WHERE p.SupplierID = %s 
                    AND MONTH(o.OrderDate) = MONTH(CURDATE())
                    AND YEAR(o.OrderDate) = YEAR(CURDATE())
            """
            monthly_result = await self._execute_one(monthly_revenue_query, (supplier_id,))
            
            # Lấy tổng doanh thu
            total_revenue_query = """
                SELECT COALESCE(SUM(od.Subtotal), 0) as TotalRevenue
                FROM OrderDetail od
                JOIN Product p ON od.ProductID = p.ProductID
                JOIN `Order` o ON od.OrderID = o.OrderID
                WHERE p.SupplierID = %s
            """
            total_result = await self._execute_one(total_revenue_query, (supplier_id,))
            
            # Kết hợp dữ liệu
            supplier_data = dict(supplier)
            supplier_data.update({
                "ProductCount": product_result["ProductCount"] if product_result else 0,
                "MonthlyRevenue": float(monthly_result["MonthlyRevenue"]) if monthly_result else 0.0,
                "TotalRevenue": float(total_result["TotalRevenue"]) if total_result else 0.0
            })
            results.append(supplier_data)
        
        return results