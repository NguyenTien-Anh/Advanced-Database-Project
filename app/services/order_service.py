"""
Order service - Business logic cho Order
"""

from typing import List, Optional, Dict, Any
from datetime import datetime
from app.models.order import Order, OrderDetail
from app.services.base_service import BaseService


class OrderService(BaseService):
    """Service cho Order operations"""
    
    def __init__(self):
        super().__init__(Order, "Order")
    
    async def get_all(self, limit: Optional[int] = None, offset: int = 0) -> List[dict]:
        """Lấy tất cả đơn hàng với thông tin khách hàng và nhân viên"""
        query = """
            SELECT 
                o.OrderID as order_id,
                o.OrderDate as order_date,
                o.CustomerID as customer_id,
                o.EmployeeID as employee_id,
                o.TotalAmount as total_amount,
                o.PaymentMethod as payment_method,
                'completed' as status,
                o.CreatedAt as created_at,
                o.UpdatedAt as updated_at,
                c.FullName as full_name,
                e.FullName as employee_name
            FROM `Order` o
            LEFT JOIN Customer c ON o.CustomerID = c.CustomerID
            JOIN Employee e ON o.EmployeeID = e.EmployeeID
            ORDER BY o.OrderDate DESC
        """
        
        if limit:
            query += f" LIMIT {limit} OFFSET {offset}"
        
        results = await self._execute_query(query)
        return results
    
    async def create_order(
        self,
        customer_id: Optional[int],
        employee_id: int,
        order_details: List[Dict[str, Any]],
        payment_method: str = "Cash"
    ) -> Order:
        """Tạo đơn hàng mới với chi tiết"""
        
        # Tính tổng tiền
        total_amount = sum(detail["quantity"] * detail["unit_price"] for detail in order_details)
        
        # Tạo order
        order_data = {
            "customer_id": customer_id,
            "employee_id": employee_id,
            "total_amount": total_amount,
            "payment_method": payment_method,
            "status": "Completed"
        }
        
        order = await self.create(order_data)
        
        # Tạo order details
        for detail in order_details:
            await self.create_order_detail(
                order.order_id,
                detail["product_id"],
                detail["quantity"],
                detail["unit_price"]
            )
        
        return order
    
    async def create_order_detail(
        self,
        order_id: int,
        product_id: int,
        quantity: int,
        unit_price: float
    ) -> OrderDetail:
        """Tạo chi tiết đơn hàng"""
        subtotal = quantity * unit_price
        
        data = {
            "order_id": order_id,
            "product_id": product_id,
            "quantity_sold": quantity,
            "unit_price": unit_price,
            "subtotal": subtotal
        }
        
        # Use BaseService to create OrderDetail
        from app.services.base_service import BaseService
        order_detail_service = BaseService(OrderDetail, "OrderDetail")
        return await order_detail_service.create(data)
    
    async def get_order_details(self, order_id: int) -> List[OrderDetail]:
        """Lấy chi tiết đơn hàng"""
        query = """
            SELECT od.*, p.ProductName
            FROM `OrderDetail` od
            JOIN Product p ON od.ProductID = p.ProductID
            WHERE od.OrderID = %s
            ORDER BY od.ProductID
        """
        results = await self._execute_query(query, (order_id,))
        return [OrderDetail.from_dict(row) for row in results]
    
    async def get_orders_by_date_range(
        self, 
        start_date: datetime, 
        end_date: datetime
    ) -> List[Order]:
        """Lấy đơn hàng theo khoảng thời gian"""
        query = """
            SELECT o.*, c.FullName as CustomerName, e.FullName as EmployeeName
            FROM `Order` o
            LEFT JOIN Customer c ON o.CustomerID = c.CustomerID
            JOIN Employee e ON o.EmployeeID = e.EmployeeID
            WHERE o.OrderDate BETWEEN %s AND %s
            ORDER BY o.OrderDate DESC
        """
        results = await self._execute_query(query, (start_date, end_date))
        return [Order.from_dict(row) for row in results]
    
    async def get_orders_by_customer(self, customer_id: int) -> List[Order]:
        """Lấy đơn hàng của khách hàng"""
        query = """
            SELECT o.*, e.FullName as EmployeeName
            FROM `Order` o
            JOIN Employee e ON o.EmployeeID = e.EmployeeID
            WHERE o.CustomerID = %s
            ORDER BY o.OrderDate DESC
        """
        results = await self._execute_query(query, (customer_id,))
        return [Order.from_dict(row) for row in results]
    
    async def get_orders_by_employee(self, employee_id: int) -> List[Order]:
        """Lấy đơn hàng của nhân viên"""
        query = """
            SELECT o.*, c.FullName as CustomerName
            FROM `Order` o
            LEFT JOIN Customer c ON o.CustomerID = c.CustomerID
            WHERE o.EmployeeID = %s
            ORDER BY o.OrderDate DESC
        """
        results = await self._execute_query(query, (employee_id,))
        return [Order.from_dict(row) for row in results]
    
    async def get_daily_sales(self, date: datetime) -> Dict[str, Any]:
        """Lấy doanh số trong ngày"""
        query = """
            SELECT 
                COUNT(*) as TotalOrders,
                COALESCE(SUM(TotalAmount), 0) as TotalSales,
                COALESCE(AVG(TotalAmount), 0) as AverageOrderValue
            FROM `Order`
            WHERE DATE(OrderDate) = DATE(%s)
        """
        result = await self._execute_one(query, (date,))
        return result or {}
    
    async def get_monthly_sales(self, month: int, year: int) -> Dict[str, Any]:
        """Lấy doanh số trong tháng"""
        query = """
            SELECT 
                COUNT(*) as TotalOrders,
                COALESCE(SUM(TotalAmount), 0) as TotalSales,
                COALESCE(AVG(TotalAmount), 0) as AverageOrderValue
            FROM `Order`
            WHERE MONTH(OrderDate) = %s AND YEAR(OrderDate) = %s
        """
        result = await self._execute_one(query, (month, year))
        return result or {}
