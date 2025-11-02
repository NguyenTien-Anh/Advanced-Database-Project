"""
Product service - Business logic cho Product
"""

from typing import List, Optional
from app.models.product import Product
from app.services.base_service import BaseService


class ProductService(BaseService):
    """Service cho Product operations"""
    
    def __init__(self):
        super().__init__(Product, "Product")
    
    async def get_detailed_products(self, limit: int = 100, offset: int = 0) -> List[dict]:
        """Lấy danh sách sản phẩm với thông tin chi tiết (category, supplier, inventory)"""
        query = """
            SELECT 
                p.ProductID as product_id,
                p.ProductName as product_name,
                p.Description as description,
                p.PurchasePrice as purchase_price,
                p.SellingPrice as selling_price,
                p.CategoryID as category_id,
                p.SupplierID as supplier_id,
                p.ExpiryDays as expiry_days,
                p.IsActive as is_active,
                p.CreatedAt as created_at,
                p.UpdatedAt as updated_at,
                c.CategoryName as category_name,
                s.SupplierName as supplier_name,
                COALESCE(SUM(i.Quantity), 0) as total_inventory,
                (p.ExpiryDays - DATEDIFF(CURDATE(), p.CreatedAt)) as days_until_expiry,
                CASE 
                    WHEN (p.ExpiryDays - DATEDIFF(CURDATE(), p.CreatedAt)) <= 7 THEN TRUE
                    ELSE FALSE
                END as is_expiring,
                CASE 
                    WHEN (p.ExpiryDays - DATEDIFF(CURDATE(), p.CreatedAt)) <= 0 THEN TRUE
                    ELSE FALSE
                END as is_expired
            FROM Product p
            LEFT JOIN Category c ON p.CategoryID = c.CategoryID
            LEFT JOIN Supplier s ON p.SupplierID = s.SupplierID
            LEFT JOIN Inventory i ON p.ProductID = i.ProductID
            GROUP BY p.ProductID, p.ProductName, p.Description, p.PurchasePrice, 
                     p.SellingPrice, p.CategoryID, p.SupplierID, p.ExpiryDays, 
                     p.IsActive, p.CreatedAt, p.UpdatedAt, c.CategoryName, s.SupplierName
            ORDER BY p.ProductName
            LIMIT %s OFFSET %s
        """
        results = await self._execute_query(query, (limit, offset))
        return results
    
    async def get_by_category(self, category_id: int) -> List[Product]:
        """Lấy sản phẩm theo danh mục"""
        query = """
            SELECT p.*, c.CategoryName, s.SupplierName
            FROM Product p
            JOIN Category c ON p.CategoryID = c.CategoryID
            JOIN Supplier s ON p.SupplierID = s.SupplierID
            WHERE p.CategoryID = %s AND p.IsActive = TRUE
            ORDER BY p.ProductName
        """
        results = await self._execute_query(query, (category_id,))
        return [Product.from_dict(row) for row in results]
    
    async def get_by_supplier(self, supplier_id: int) -> List[Product]:
        """Lấy sản phẩm theo nhà cung cấp"""
        query = """
            SELECT p.*, c.CategoryName, s.SupplierName
            FROM Product p
            JOIN Category c ON p.CategoryID = c.CategoryID
            JOIN Supplier s ON p.SupplierID = s.SupplierID
            WHERE p.SupplierID = %s AND p.IsActive = TRUE
            ORDER BY p.ProductName
        """
        results = await self._execute_query(query, (supplier_id,))
        return [Product.from_dict(row) for row in results]
    
    async def get_expiring_products(self) -> List[dict]:
        """Lấy sản phẩm sắp hết hạn"""
        query = """
            SELECT 
                p.ProductID,
                p.ProductName,
                p.ExpiryDays,
                DATEDIFF(CURDATE(), p.CreatedAt) as DaysSinceCreated,
                (p.ExpiryDays - DATEDIFF(CURDATE(), p.CreatedAt)) as DaysUntilExpiry,
                c.ExpiryDaysThreshold,
                c.DiscountPercentage,
                CASE 
                    WHEN (p.ExpiryDays - DATEDIFF(CURDATE(), p.CreatedAt)) <= c.ExpiryDaysThreshold THEN 'Expiring Soon'
                    WHEN (p.ExpiryDays - DATEDIFF(CURDATE(), p.CreatedAt)) <= 0 THEN 'Expired'
                    ELSE 'Fresh'
                END as ExpiryStatus
            FROM Product p
            JOIN Category c ON p.CategoryID = c.CategoryID
            WHERE (p.ExpiryDays - DATEDIFF(CURDATE(), p.CreatedAt)) <= c.ExpiryDaysThreshold
            AND p.IsActive = TRUE
            ORDER BY DaysUntilExpiry ASC
        """
        results = await self._execute_query(query)
        return results
    
    async def update_price_for_expiring(self) -> int:
        """Cập nhật giá cho sản phẩm sắp hết hạn"""
        query = """
            UPDATE Product p
            JOIN Category c ON p.CategoryID = c.CategoryID
            SET p.SellingPrice = p.SellingPrice * (1 - c.DiscountPercentage / 100)
            WHERE (p.ExpiryDays - DATEDIFF(CURDATE(), p.CreatedAt)) <= c.ExpiryDaysThreshold
            AND p.IsActive = TRUE
        """
        await self._execute_query(query, fetch=False)
        
        # Lấy số lượng sản phẩm được cập nhật
        count_query = """
            SELECT COUNT(*) as count
            FROM Product p
            JOIN Category c ON p.CategoryID = c.CategoryID
            WHERE (p.ExpiryDays - DATEDIFF(CURDATE(), p.CreatedAt)) <= c.ExpiryDaysThreshold
            AND p.IsActive = TRUE
        """
        result = await self._execute_scalar(count_query)
        return result or 0
    
    async def get_monthly_revenue(self, month: int, year: int) -> List[dict]:
        """Lấy doanh thu sản phẩm theo tháng"""
        query = """
            SELECT 
                p.ProductID,
                p.ProductName,
                SUM(od.QuantitySold) as TotalQuantitySold,
                SUM(od.Subtotal) as TotalRevenue
            FROM Product p
            JOIN `OrderDetail` od ON p.ProductID = od.ProductID
            JOIN `Order` o ON od.OrderID = o.OrderID
            WHERE MONTH(o.OrderDate) = %s AND YEAR(o.OrderDate) = %s
            GROUP BY p.ProductID, p.ProductName
            ORDER BY TotalRevenue DESC
        """
        results = await self._execute_query(query, (month, year))
        return results