"""
Report service - Business logic cho các báo cáo
"""

from typing import List, Dict, Any, Optional
from datetime import datetime, date
from app.core.database import DatabaseOperations


class ReportService:
    """Service cho các báo cáo và thống kê"""
    
    async def get_product_sales_ranking(self, month: int, year: int) -> List[Dict[str, Any]]:
        """Xếp hạng sản phẩm theo doanh thu tháng"""
        query = """
            SELECT 
                p.ProductID as ProductID,
                p.ProductName as ProductName,
                c.CategoryName as CategoryName,
                COALESCE(SUM(od.QuantitySold), 0) as TotalQuantitySold,
                COALESCE(SUM(od.Subtotal), 0) as TotalRevenue,
                RANK() OVER (ORDER BY COALESCE(SUM(od.Subtotal), 0) DESC) as RevenueRank,
                COALESCE(SUM(i.Quantity), 0) as TotalInventory
            FROM Product p
            LEFT JOIN Category c ON p.CategoryID = c.CategoryID
            LEFT JOIN `OrderDetail` od ON p.ProductID = od.ProductID
            LEFT JOIN `Order` o ON od.OrderID = o.OrderID AND MONTH(o.OrderDate) = %s AND YEAR(o.OrderDate) = %s
            LEFT JOIN Inventory i ON p.ProductID = i.ProductID
            WHERE p.IsActive = TRUE
            GROUP BY p.ProductID, p.ProductName, c.CategoryName
            HAVING TotalRevenue > 0
            ORDER BY TotalRevenue DESC
        """
        results = await DatabaseOperations.execute_query(query, (month, year))
        return results
    
    async def get_customer_ranking(self) -> List[Dict[str, Any]]:
        """Xếp hạng khách hàng theo tổng chi tiêu"""
        query = """
            SELECT 
                c.CustomerID,
                c.FullName,
                c.Phone,
                COALESCE(SUM(o.TotalAmount), 0) as TotalSpent,
                c.CustomerRank,
                COUNT(o.OrderID) as TotalOrders,
                RANK() OVER (ORDER BY COALESCE(SUM(o.TotalAmount), 0) DESC) as SpendingRank
            FROM Customer c
            LEFT JOIN `Order` o ON c.CustomerID = o.CustomerID
            GROUP BY c.CustomerID, c.FullName, c.Phone, c.CustomerRank
            ORDER BY TotalSpent DESC
        """
        results = await DatabaseOperations.execute_query(query)
        return results
    
    async def get_supplier_ranking(self) -> List[Dict[str, Any]]:
        """Xếp hạng nhà cung cấp theo doanh thu"""
        query = """
            SELECT 
                s.SupplierID,
                s.SupplierName,
                s.ContactPerson,
                s.TotalRevenue,
                COUNT(DISTINCT p.ProductID) as TotalProducts,
                RANK() OVER (ORDER BY s.TotalRevenue DESC) as RevenueRank
            FROM Supplier s
            LEFT JOIN Product p ON s.SupplierID = p.SupplierID
            GROUP BY s.SupplierID, s.SupplierName, s.ContactPerson, s.TotalRevenue
            ORDER BY s.TotalRevenue DESC
        """
        results = await DatabaseOperations.execute_query(query)
        return results
    
    async def get_inventory_overview(self, sort_by: str = 'product_name', category_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Tổng quan tồn kho"""
        base_query = """
            SELECT 
                p.ProductID,
                p.ProductName,
                c.CategoryName,
                COALESCE(SUM(i.Quantity), 0) as WarehouseQty,
                COALESCE(SUM(d.CurrentDisplayQty), 0) as DisplayQty,
                (COALESCE(SUM(i.Quantity), 0) + COALESCE(SUM(d.CurrentDisplayQty), 0)) as TotalQty
            FROM Product p
            LEFT JOIN Category c ON p.CategoryID = c.CategoryID
            LEFT JOIN Inventory i ON p.ProductID = i.ProductID
            LEFT JOIN Display d ON p.ProductID = d.ProductID
            WHERE p.IsActive = TRUE
        """
        
        params = []
        if category_id:
            base_query += " AND p.CategoryID = %s"
            params.append(category_id)
        
        base_query += " GROUP BY p.ProductID, p.ProductName, c.CategoryName"
        
        # Add sorting
        if sort_by == 'product_name':
            base_query += " ORDER BY p.ProductName"
        elif sort_by == 'category':
            base_query += " ORDER BY c.CategoryName"
        elif sort_by == 'warehouse_qty':
            base_query += " ORDER BY WarehouseQty DESC"
        elif sort_by == 'display_qty':
            base_query += " ORDER BY DisplayQty DESC"
        elif sort_by == 'total_qty':
            base_query += " ORDER BY TotalQty DESC"
        else:
            base_query += " ORDER BY p.ProductName"
        
        results = await DatabaseOperations.execute_query(base_query, tuple(params))
        return results
    
    async def get_employee_sales_ranking(self, month: int, year: int) -> List[Dict[str, Any]]:
        """Xếp hạng nhân viên theo doanh số tháng"""
        query = """
            SELECT 
                e.EmployeeID,
                e.FullName,
                p.PositionName,
                COUNT(o.OrderID) as TotalOrders,
                COALESCE(SUM(o.TotalAmount), 0) as TotalSales,
                RANK() OVER (ORDER BY COALESCE(SUM(o.TotalAmount), 0) DESC) as SalesRank
            FROM Employee e
            JOIN Position p ON e.PositionID = p.PositionID
            LEFT JOIN `Order` o ON e.EmployeeID = o.EmployeeID 
                AND MONTH(o.OrderDate) = %s 
                AND YEAR(o.OrderDate) = %s
            WHERE e.IsActive = TRUE
            GROUP BY e.EmployeeID, e.FullName, p.PositionName
            ORDER BY TotalSales DESC
        """
        results = await DatabaseOperations.execute_query(query, (month, year))
        return results
    
    async def get_low_stock_alerts(self) -> List[Dict[str, Any]]:
        """Cảnh báo hàng sắp hết"""
        query = """
            SELECT 
                d.CounterID,
                c.CounterName,
                d.ProductID,
                p.ProductName,
                d.CurrentDisplayQty,
                d.MaxDisplayQty,
                cat.LowStockThreshold,
                CASE 
                    WHEN d.CurrentDisplayQty <= cat.LowStockThreshold THEN 'Low Stock'
                    WHEN d.CurrentDisplayQty = 0 THEN 'Out of Stock'
                    ELSE 'Normal'
                END as StockStatus
            FROM Display d
            JOIN Counter c ON d.CounterID = c.CounterID
            JOIN Product p ON d.ProductID = p.ProductID
            JOIN Category cat ON p.CategoryID = cat.CategoryID
            WHERE d.CurrentDisplayQty <= cat.LowStockThreshold
            AND p.IsActive = TRUE AND c.IsActive = TRUE
            ORDER BY d.CurrentDisplayQty ASC
        """
        results = await DatabaseOperations.execute_query(query)
        return results
    
    async def get_inventory_overview(self, sort_by: str = 'product_name', category_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Tổng quan tồn kho"""
        base_query = """
            SELECT 
                p.ProductID,
                p.ProductName,
                c.CategoryName,
                COALESCE(SUM(i.Quantity), 0) as WarehouseQty,
                COALESCE(SUM(d.CurrentDisplayQty), 0) as DisplayQty,
                (COALESCE(SUM(i.Quantity), 0) + COALESCE(SUM(d.CurrentDisplayQty), 0)) as TotalQty
            FROM Product p
            LEFT JOIN Category c ON p.CategoryID = c.CategoryID
            LEFT JOIN Inventory i ON p.ProductID = i.ProductID
            LEFT JOIN Display d ON p.ProductID = d.ProductID
            WHERE p.IsActive = TRUE
        """
        
        params = []
        if category_id:
            base_query += " AND p.CategoryID = %s"
            params.append(category_id)
        
        base_query += " GROUP BY p.ProductID, p.ProductName, c.CategoryName"
        
        # Add sorting
        if sort_by == 'product_name':
            base_query += " ORDER BY p.ProductName"
        elif sort_by == 'category':
            base_query += " ORDER BY c.CategoryName"
        elif sort_by == 'warehouse_qty':
            base_query += " ORDER BY WarehouseQty DESC"
        elif sort_by == 'display_qty':
            base_query += " ORDER BY DisplayQty DESC"
        elif sort_by == 'total_qty':
            base_query += " ORDER BY TotalQty DESC"
        else:
            base_query += " ORDER BY p.ProductName"
        
        results = await DatabaseOperations.execute_query(base_query, tuple(params))
        return results
    
    async def get_expiring_products(self) -> List[Dict[str, Any]]:
        """Sản phẩm sắp hết hạn"""
        query = """
            SELECT 
                p.ProductID,
                p.ProductName,
                c.CategoryName,
                p.ExpiryDays,
                DATEDIFF(CURDATE(), p.CreatedAt) as DaysSinceCreated,
                (p.ExpiryDays - DATEDIFF(CURDATE(), p.CreatedAt)) as days_until_expiry,
                c.ExpiryDaysThreshold,
                c.DiscountPercentage,
                p.SellingPrice,
                COALESCE(SUM(i.Quantity), 0) as total_inventory,
                CASE 
                    WHEN (p.ExpiryDays - DATEDIFF(CURDATE(), p.CreatedAt)) <= c.ExpiryDaysThreshold THEN 'Expiring Soon'
                    WHEN (p.ExpiryDays - DATEDIFF(CURDATE(), p.CreatedAt)) <= 0 THEN 'Expired'
                    ELSE 'Fresh'
                END as ExpiryStatus
            FROM Product p
            JOIN Category c ON p.CategoryID = c.CategoryID
            LEFT JOIN Inventory i ON p.ProductID = i.ProductID
            WHERE (p.ExpiryDays - DATEDIFF(CURDATE(), p.CreatedAt)) <= c.ExpiryDaysThreshold
            AND p.IsActive = TRUE
            GROUP BY p.ProductID, p.ProductName, c.CategoryName, p.ExpiryDays, 
                     p.CreatedAt, c.ExpiryDaysThreshold, c.DiscountPercentage, p.SellingPrice
            ORDER BY days_until_expiry ASC
        """
        results = await DatabaseOperations.execute_query(query)
        return results
    
    async def get_inventory_overview(self, sort_by: str = 'product_name', category_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Tổng quan tồn kho"""
        base_query = """
            SELECT 
                p.ProductID,
                p.ProductName,
                c.CategoryName,
                COALESCE(SUM(i.Quantity), 0) as WarehouseQty,
                COALESCE(SUM(d.CurrentDisplayQty), 0) as DisplayQty,
                (COALESCE(SUM(i.Quantity), 0) + COALESCE(SUM(d.CurrentDisplayQty), 0)) as TotalQty
            FROM Product p
            LEFT JOIN Category c ON p.CategoryID = c.CategoryID
            LEFT JOIN Inventory i ON p.ProductID = i.ProductID
            LEFT JOIN Display d ON p.ProductID = d.ProductID
            WHERE p.IsActive = TRUE
        """
        
        params = []
        if category_id:
            base_query += " AND p.CategoryID = %s"
            params.append(category_id)
        
        base_query += " GROUP BY p.ProductID, p.ProductName, c.CategoryName"
        
        # Add sorting
        if sort_by == 'product_name':
            base_query += " ORDER BY p.ProductName"
        elif sort_by == 'category':
            base_query += " ORDER BY c.CategoryName"
        elif sort_by == 'warehouse_qty':
            base_query += " ORDER BY WarehouseQty DESC"
        elif sort_by == 'display_qty':
            base_query += " ORDER BY DisplayQty DESC"
        elif sort_by == 'total_qty':
            base_query += " ORDER BY TotalQty DESC"
        else:
            base_query += " ORDER BY p.ProductName"
        
        results = await DatabaseOperations.execute_query(base_query, tuple(params))
        return results
    
    async def get_out_of_stock_in_warehouse(self) -> List[Dict[str, Any]]:
        """Sản phẩm hết hàng trong kho nhưng còn trên quầy"""
        query = """
            SELECT 
                d.CounterID,
                c.CounterName,
                d.ProductID,
                p.ProductName,
                d.CurrentDisplayQty,
                COALESCE(SUM(i.Quantity), 0) as TotalWarehouseQuantity
            FROM Display d
            JOIN Counter c ON d.CounterID = c.CounterID
            JOIN Product p ON d.ProductID = p.ProductID
            LEFT JOIN Inventory i ON p.ProductID = i.ProductID
            WHERE p.IsActive = TRUE AND c.IsActive = TRUE
            GROUP BY d.CounterID, d.ProductID, p.ProductName, d.CurrentDisplayQty, c.CounterName
            HAVING TotalWarehouseQuantity = 0 AND d.CurrentDisplayQty > 0
            ORDER BY d.CurrentDisplayQty DESC
        """
        results = await DatabaseOperations.execute_query(query)
        return results
    
    async def get_inventory_overview(self, sort_by: str = 'product_name', category_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Tổng quan tồn kho"""
        base_query = """
            SELECT 
                p.ProductID,
                p.ProductName,
                c.CategoryName,
                COALESCE(SUM(i.Quantity), 0) as WarehouseQty,
                COALESCE(SUM(d.CurrentDisplayQty), 0) as DisplayQty,
                (COALESCE(SUM(i.Quantity), 0) + COALESCE(SUM(d.CurrentDisplayQty), 0)) as TotalQty
            FROM Product p
            LEFT JOIN Category c ON p.CategoryID = c.CategoryID
            LEFT JOIN Inventory i ON p.ProductID = i.ProductID
            LEFT JOIN Display d ON p.ProductID = d.ProductID
            WHERE p.IsActive = TRUE
        """
        
        params = []
        if category_id:
            base_query += " AND p.CategoryID = %s"
            params.append(category_id)
        
        base_query += " GROUP BY p.ProductID, p.ProductName, c.CategoryName"
        
        # Add sorting
        if sort_by == 'product_name':
            base_query += " ORDER BY p.ProductName"
        elif sort_by == 'category':
            base_query += " ORDER BY c.CategoryName"
        elif sort_by == 'warehouse_qty':
            base_query += " ORDER BY WarehouseQty DESC"
        elif sort_by == 'display_qty':
            base_query += " ORDER BY DisplayQty DESC"
        elif sort_by == 'total_qty':
            base_query += " ORDER BY TotalQty DESC"
        else:
            base_query += " ORDER BY p.ProductName"
        
        results = await DatabaseOperations.execute_query(base_query, tuple(params))
        return results
    
    async def get_daily_sales_summary(self, target_date: date) -> Dict[str, Any]:
        """Tóm tắt doanh số ngày"""
        query = """
            SELECT 
                COUNT(*) as TotalOrders,
                COALESCE(SUM(TotalAmount), 0) as TotalSales,
                COALESCE(AVG(TotalAmount), 0) as AverageOrderValue,
                COUNT(DISTINCT CustomerID) as UniqueCustomers,
                COUNT(DISTINCT EmployeeID) as ActiveEmployees
            FROM `Order`
            WHERE DATE(OrderDate) = %s
        """
        result = await DatabaseOperations.execute_one(query, (target_date,))
        return result or {}
    
    async def get_monthly_sales_summary(self, month: int, year: int) -> Dict[str, Any]:
        """Tóm tắt doanh số tháng"""
        query = """
            SELECT 
                COUNT(*) as TotalOrders,
                COALESCE(SUM(TotalAmount), 0) as TotalSales,
                COALESCE(AVG(TotalAmount), 0) as AverageOrderValue,
                COUNT(DISTINCT CustomerID) as UniqueCustomers,
                COUNT(DISTINCT EmployeeID) as ActiveEmployees
            FROM `Order`
            WHERE MONTH(OrderDate) = %s AND YEAR(OrderDate) = %s
        """
        result = await DatabaseOperations.execute_one(query, (month, year))
        return result or {}
    
    async def get_category_sales(self, month: int, year: int) -> List[Dict[str, Any]]:
        """Doanh số theo danh mục"""
        query = """
            SELECT 
                c.CategoryID,
                c.CategoryName,
                COUNT(DISTINCT p.ProductID) as TotalProducts,
                SUM(od.QuantitySold) as TotalQuantitySold,
                SUM(od.Subtotal) as TotalRevenue,
                RANK() OVER (ORDER BY SUM(od.Subtotal) DESC) as CategoryRank
            FROM Category c
            JOIN Product p ON c.CategoryID = p.CategoryID
            JOIN `OrderDetail` od ON p.ProductID = od.ProductID
            JOIN `Order` o ON od.OrderID = o.OrderID
            WHERE MONTH(o.OrderDate) = %s AND YEAR(o.OrderDate) = %s
            GROUP BY c.CategoryID, c.CategoryName
            ORDER BY TotalRevenue DESC
        """
        results = await DatabaseOperations.execute_query(query, (month, year))
        return results
    
    async def get_customer_statistics(self) -> Dict[str, Any]:
        """Thống kê khách hàng"""
        query = """
            SELECT 
                COUNT(*) as total_customers,
                SUM(CASE WHEN CustomerRank = 'Diamond' THEN 1 ELSE 0 END) as diamond_customers,
                SUM(CASE WHEN CustomerRank = 'Gold' THEN 1 ELSE 0 END) as gold_customers,
                SUM(CASE WHEN CustomerRank = 'Silver' THEN 1 ELSE 0 END) as silver_customers,
                SUM(CASE WHEN CustomerRank = 'Bronze' OR CustomerRank IS NULL THEN 1 ELSE 0 END) as bronze_customers,
                COALESCE(SUM(TotalSpent), 0) as total_spent,
                COALESCE(AVG(TotalSpent), 0) as average_spent
            FROM Customer
        """
        result = await DatabaseOperations.execute_one(query)
        return result or {}
    
    async def get_supplier_statistics(self) -> Dict[str, Any]:
        """Thống kê nhà cung cấp"""
        query = """
            SELECT 
                COUNT(*) as total_suppliers,
                COUNT(*) as active_suppliers,
                0 as inactive_suppliers,
                COALESCE(SUM(TotalRevenue), 0) as total_revenue,
                COALESCE(AVG(TotalRevenue), 0) as average_revenue
            FROM Supplier
        """
        result = await DatabaseOperations.execute_one(query)
        
        # Get total products count
        products_query = """
            SELECT COUNT(*) as total_products
            FROM Product
        """
        products_result = await DatabaseOperations.execute_one(products_query)
        
        if result and products_result:
            result['total_products'] = products_result['total_products']
        
        return result or {}
    
    async def get_employee_statistics(self) -> Dict[str, Any]:
        """Thống kê nhân viên"""
        query = """
            SELECT 
                COUNT(*) as total_employees,
                SUM(CASE WHEN IsActive = TRUE THEN 1 ELSE 0 END) as active_employees,
                SUM(CASE WHEN IsActive = FALSE THEN 1 ELSE 0 END) as inactive_employees
            FROM Employee
        """
        result = await DatabaseOperations.execute_one(query)
        
        # Get salary statistics from EmployeeSalary table
        salary_query = """
            SELECT 
                COALESCE(SUM(TotalSalary), 0) as total_salary,
                COALESCE(AVG(TotalSalary), 0) as average_salary
            FROM EmployeeSalary
            WHERE SalaryYear = YEAR(CURDATE())
        """
        salary_result = await DatabaseOperations.execute_one(salary_query)
        
        if result and salary_result:
            result.update(salary_result)
        
        return result or {}
    
    async def get_inventory_statistics(self) -> Dict[str, Any]:
        """Thống kê tồn kho"""
        query = """
            SELECT 
                COUNT(DISTINCT ProductID) as total_products,
                SUM(Quantity) as total_quantity,
                COUNT(CASE WHEN Quantity <= 10 THEN 1 END) as low_stock_products,
                COUNT(CASE WHEN Quantity = 0 THEN 1 END) as out_of_stock_products
            FROM Inventory
        """
        result = await DatabaseOperations.execute_one(query)
        return result or {}
    
    async def get_product_statistics(self) -> Dict[str, Any]:
        """Thống kê sản phẩm"""
        query = """
            SELECT 
                COUNT(*) as total_products,
                SUM(CASE WHEN IsActive = TRUE THEN 1 ELSE 0 END) as active_products,
                SUM(CASE WHEN IsActive = FALSE THEN 1 ELSE 0 END) as inactive_products,
                COUNT(DISTINCT CategoryID) as total_categories,
                COUNT(DISTINCT SupplierID) as total_suppliers,
                COALESCE(AVG(SellingPrice), 0) as average_price,
                COALESCE(MIN(SellingPrice), 0) as min_price,
                COALESCE(MAX(SellingPrice), 0) as max_price
            FROM Product
        """
        result = await DatabaseOperations.execute_one(query)
        return result or {}
    
    async def get_products_by_category(self) -> List[Dict[str, Any]]:
        """Sản phẩm theo danh mục"""
        query = """
            SELECT 
                c.CategoryID,
                c.CategoryName,
                COUNT(p.ProductID) as product_count,
                COALESCE(SUM(d.CurrentDisplayQty), 0) as total_inventory,
                COALESCE(SUM(
                    CASE 
                        WHEN o.OrderDate >= DATE_SUB(CURDATE(), INTERVAL 1 MONTH) 
                        THEN od.QuantitySold * od.UnitPrice 
                        ELSE 0 
                    END
                ), 0) as monthly_revenue
            FROM Category c
            LEFT JOIN Product p ON c.CategoryID = p.CategoryID AND p.IsActive = TRUE
            LEFT JOIN Display d ON p.ProductID = d.ProductID
            LEFT JOIN Inventory i ON p.ProductID = i.ProductID
            LEFT JOIN `OrderDetail` od ON p.ProductID = od.ProductID
            LEFT JOIN `Order` o ON od.OrderID = o.OrderID
            GROUP BY c.CategoryID, c.CategoryName
            ORDER BY product_count DESC
        """
        results = await DatabaseOperations.execute_query(query)
        return results
    
    async def get_inventory_overview(self, sort_by: str = 'product_name', category_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Tổng quan tồn kho"""
        base_query = """
            SELECT 
                p.ProductID,
                p.ProductName,
                c.CategoryName,
                COALESCE(SUM(i.Quantity), 0) as WarehouseQty,
                COALESCE(SUM(d.CurrentDisplayQty), 0) as DisplayQty,
                (COALESCE(SUM(i.Quantity), 0) + COALESCE(SUM(d.CurrentDisplayQty), 0)) as TotalQty
            FROM Product p
            LEFT JOIN Category c ON p.CategoryID = c.CategoryID
            LEFT JOIN Inventory i ON p.ProductID = i.ProductID
            LEFT JOIN Display d ON p.ProductID = d.ProductID
            WHERE p.IsActive = TRUE
        """
        
        params = []
        if category_id:
            base_query += " AND p.CategoryID = %s"
            params.append(category_id)
        
        base_query += " GROUP BY p.ProductID, p.ProductName, c.CategoryName"
        
        # Add sorting
        if sort_by == 'product_name':
            base_query += " ORDER BY p.ProductName"
        elif sort_by == 'category':
            base_query += " ORDER BY c.CategoryName"
        elif sort_by == 'warehouse_qty':
            base_query += " ORDER BY WarehouseQty DESC"
        elif sort_by == 'display_qty':
            base_query += " ORDER BY DisplayQty DESC"
        elif sort_by == 'total_qty':
            base_query += " ORDER BY TotalQty DESC"
        else:
            base_query += " ORDER BY p.ProductName"
        
        results = await DatabaseOperations.execute_query(base_query, tuple(params))
        return results
    
    async def get_products_by_counter(self) -> List[Dict[str, Any]]:
        """Sản phẩm theo quầy"""
        query = """
            SELECT 
                c.CounterID,
                c.CounterName,
                c.Location,
                COUNT(d.ProductID) as ProductCount,
                COALESCE(SUM(d.CurrentDisplayQty), 0) as TotalDisplayQty,
                COALESCE(SUM(
                    CASE 
                        WHEN o.OrderDate >= DATE_SUB(CURDATE(), INTERVAL 1 MONTH) 
                        THEN od.QuantitySold * od.UnitPrice 
                        ELSE 0 
                    END
                ), 0) as MonthlyRevenue
            FROM Counter c
            LEFT JOIN Display d ON c.CounterID = d.CounterID
            LEFT JOIN OrderDetail od ON d.ProductID = od.ProductID
            LEFT JOIN `Order` o ON od.OrderID = o.OrderID
            WHERE c.IsActive = TRUE
            GROUP BY c.CounterID, c.CounterName, c.Location
            ORDER BY ProductCount DESC
        """
        results = await DatabaseOperations.execute_query(query)
        return results
    
    async def get_inventory_overview(self, sort_by: str = 'product_name', category_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Tổng quan tồn kho"""
        base_query = """
            SELECT 
                p.ProductID,
                p.ProductName,
                c.CategoryName,
                COALESCE(SUM(i.Quantity), 0) as WarehouseQty,
                COALESCE(SUM(d.CurrentDisplayQty), 0) as DisplayQty,
                (COALESCE(SUM(i.Quantity), 0) + COALESCE(SUM(d.CurrentDisplayQty), 0)) as TotalQty
            FROM Product p
            LEFT JOIN Category c ON p.CategoryID = c.CategoryID
            LEFT JOIN Inventory i ON p.ProductID = i.ProductID
            LEFT JOIN Display d ON p.ProductID = d.ProductID
            WHERE p.IsActive = TRUE
        """
        
        params = []
        if category_id:
            base_query += " AND p.CategoryID = %s"
            params.append(category_id)
        
        base_query += " GROUP BY p.ProductID, p.ProductName, c.CategoryName"
        
        # Add sorting
        if sort_by == 'product_name':
            base_query += " ORDER BY p.ProductName"
        elif sort_by == 'category':
            base_query += " ORDER BY c.CategoryName"
        elif sort_by == 'warehouse_qty':
            base_query += " ORDER BY WarehouseQty DESC"
        elif sort_by == 'display_qty':
            base_query += " ORDER BY DisplayQty DESC"
        elif sort_by == 'total_qty':
            base_query += " ORDER BY TotalQty DESC"
        else:
            base_query += " ORDER BY p.ProductName"
        
        results = await DatabaseOperations.execute_query(base_query, tuple(params))
        return results
    
    async def get_low_stock_on_display(self) -> List[Dict[str, Any]]:
        """Sản phẩm sắp hết trên quầy"""
        query = """
            SELECT 
                d.CounterID,
                c.CounterName,
                d.ProductID,
                p.ProductName,
                d.CurrentDisplayQty,
                d.MaxDisplayQty,
                cat.LowStockThreshold,
                COALESCE(SUM(i.Quantity), 0) as WarehouseQty,
                CASE 
                    WHEN d.CurrentDisplayQty <= cat.LowStockThreshold THEN 'Low Stock'
                    WHEN d.CurrentDisplayQty = 0 THEN 'Out of Stock'
                    ELSE 'Normal'
                END as StockStatus
            FROM Display d
            JOIN Counter c ON d.CounterID = c.CounterID
            JOIN Product p ON d.ProductID = p.ProductID
            JOIN Category cat ON p.CategoryID = cat.CategoryID
            LEFT JOIN Inventory i ON p.ProductID = i.ProductID
            WHERE d.CurrentDisplayQty <= cat.LowStockThreshold
            AND p.IsActive = TRUE AND c.IsActive = TRUE
            GROUP BY d.CounterID, d.ProductID, c.CounterName, p.ProductName, 
                     d.CurrentDisplayQty, d.MaxDisplayQty, cat.LowStockThreshold
            ORDER BY d.CurrentDisplayQty ASC
        """
        results = await DatabaseOperations.execute_query(query)
        return results
    
    async def get_inventory_overview(self, sort_by: str = 'product_name', category_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Tổng quan tồn kho"""
        base_query = """
            SELECT 
                p.ProductID,
                p.ProductName,
                c.CategoryName,
                COALESCE(SUM(i.Quantity), 0) as WarehouseQty,
                COALESCE(SUM(d.CurrentDisplayQty), 0) as DisplayQty,
                (COALESCE(SUM(i.Quantity), 0) + COALESCE(SUM(d.CurrentDisplayQty), 0)) as TotalQty
            FROM Product p
            LEFT JOIN Category c ON p.CategoryID = c.CategoryID
            LEFT JOIN Inventory i ON p.ProductID = i.ProductID
            LEFT JOIN Display d ON p.ProductID = d.ProductID
            WHERE p.IsActive = TRUE
        """
        
        params = []
        if category_id:
            base_query += " AND p.CategoryID = %s"
            params.append(category_id)
        
        base_query += " GROUP BY p.ProductID, p.ProductName, c.CategoryName"
        
        # Add sorting
        if sort_by == 'product_name':
            base_query += " ORDER BY p.ProductName"
        elif sort_by == 'category':
            base_query += " ORDER BY c.CategoryName"
        elif sort_by == 'warehouse_qty':
            base_query += " ORDER BY WarehouseQty DESC"
        elif sort_by == 'display_qty':
            base_query += " ORDER BY DisplayQty DESC"
        elif sort_by == 'total_qty':
            base_query += " ORDER BY TotalQty DESC"
        else:
            base_query += " ORDER BY p.ProductName"
        
        results = await DatabaseOperations.execute_query(base_query, tuple(params))
        return results
    
    async def get_expired_products(self) -> List[Dict[str, Any]]:
        """Sản phẩm đã hết hạn"""
        query = """
            SELECT 
                p.ProductID,
                p.ProductName,
                c.CategoryName,
                p.ExpiryDays,
                DATEDIFF(CURDATE(), p.CreatedAt) as DaysSinceCreated,
                (p.ExpiryDays - DATEDIFF(CURDATE(), p.CreatedAt)) as DaysUntilExpiry,
                c.ExpiryDaysThreshold,
                c.DiscountPercentage,
                p.SellingPrice,
                COALESCE(SUM(i.Quantity), 0) as total_inventory,
                DATE_ADD(p.CreatedAt, INTERVAL p.ExpiryDays DAY) as expiry_date,
                CASE 
                    WHEN (p.ExpiryDays - DATEDIFF(CURDATE(), p.CreatedAt)) <= 0 THEN 'Expired'
                    WHEN (p.ExpiryDays - DATEDIFF(CURDATE(), p.CreatedAt)) <= c.ExpiryDaysThreshold THEN 'Expiring Soon'
                    ELSE 'Fresh'
                END as ExpiryStatus
            FROM Product p
            JOIN Category c ON p.CategoryID = c.CategoryID
            LEFT JOIN Inventory i ON p.ProductID = i.ProductID
            WHERE (p.ExpiryDays - DATEDIFF(CURDATE(), p.CreatedAt)) <= 0
            AND p.IsActive = TRUE
            GROUP BY p.ProductID, p.ProductName, c.CategoryName, p.ExpiryDays, 
                     p.CreatedAt, c.ExpiryDaysThreshold, c.DiscountPercentage, p.SellingPrice
            ORDER BY DaysUntilExpiry ASC
        """
        results = await DatabaseOperations.execute_query(query)
        return results
    
    async def get_inventory_overview(self, sort_by: str = 'product_name', category_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Tổng quan tồn kho"""
        base_query = """
            SELECT 
                p.ProductID,
                p.ProductName,
                c.CategoryName,
                COALESCE(SUM(i.Quantity), 0) as WarehouseQty,
                COALESCE(SUM(d.CurrentDisplayQty), 0) as DisplayQty,
                (COALESCE(SUM(i.Quantity), 0) + COALESCE(SUM(d.CurrentDisplayQty), 0)) as TotalQty
            FROM Product p
            LEFT JOIN Category c ON p.CategoryID = c.CategoryID
            LEFT JOIN Inventory i ON p.ProductID = i.ProductID
            LEFT JOIN Display d ON p.ProductID = d.ProductID
            WHERE p.IsActive = TRUE
        """
        
        params = []
        if category_id:
            base_query += " AND p.CategoryID = %s"
            params.append(category_id)
        
        base_query += " GROUP BY p.ProductID, p.ProductName, c.CategoryName"
        
        # Add sorting
        if sort_by == 'product_name':
            base_query += " ORDER BY p.ProductName"
        elif sort_by == 'category':
            base_query += " ORDER BY c.CategoryName"
        elif sort_by == 'warehouse_qty':
            base_query += " ORDER BY WarehouseQty DESC"
        elif sort_by == 'display_qty':
            base_query += " ORDER BY DisplayQty DESC"
        elif sort_by == 'total_qty':
            base_query += " ORDER BY TotalQty DESC"
        else:
            base_query += " ORDER BY p.ProductName"
        
        results = await DatabaseOperations.execute_query(base_query, tuple(params))
        return results