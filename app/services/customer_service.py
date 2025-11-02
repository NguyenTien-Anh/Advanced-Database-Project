"""
Customer service - Business logic cho Customer
"""

from typing import List, Optional
from app.models.customer import Customer, MemberCard
from app.services.base_service import BaseService


class CustomerService(BaseService):
    """Service cho Customer operations"""
    
    def __init__(self):
        super().__init__(Customer, "Customer")
    
    async def get_vip_customers(self) -> List[Customer]:
        """Lấy khách hàng VIP (Gold, Diamond)"""
        query = """
            SELECT * FROM Customer 
            WHERE CustomerRank IN ('Gold', 'Diamond')
            ORDER BY TotalSpent DESC
        """
        results = await self._execute_query(query)
        return [Customer.from_dict(row) for row in results]
    
    async def create_customer(
        self,
        full_name: str,
        phone: Optional[str] = None,
        email: Optional[str] = None,
        address: Optional[str] = None
    ) -> Customer:
        """Tạo khách hàng mới"""
        data = {
            "FullName": full_name,
            "Phone": phone,
            "Email": email,
            "Address": address,
            "TotalSpent": 0.0,
            "CustomerRank": "Bronze"
        }
        return await self.create(data)
    
    async def get_customer_ranking(self) -> List[dict]:
        """Xếp hạng khách hàng theo chi tiêu"""
        query = """
            SELECT 
                c.CustomerID,
                c.FullName,
                c.TotalSpent,
                c.CustomerRank,
                COUNT(o.OrderID) as TotalOrders,
                RANK() OVER (ORDER BY c.TotalSpent DESC) as SpendingRank
            FROM Customer c
            LEFT JOIN `Order` o ON c.CustomerID = o.CustomerID
            GROUP BY c.CustomerID, c.FullName, c.TotalSpent, c.CustomerRank
            ORDER BY c.TotalSpent DESC
        """
        results = await self._execute_query(query)
        return results
    
    async def get_customer_orders(self, customer_id: int) -> List[dict]:
        """Lấy danh sách đơn hàng của khách hàng"""
        query = """
            SELECT 
                o.OrderID,
                o.OrderDate,
                o.TotalAmount,
                'completed' as Status,
                o.PaymentMethod,
                e.FullName as EmployeeName
            FROM `Order` o
            JOIN Employee e ON o.EmployeeID = e.EmployeeID
            WHERE o.CustomerID = %s
            ORDER BY o.OrderDate DESC
        """
        results = await self._execute_query(query, (customer_id,))
        return results
    
    async def get_customer_stats(self, customer_id: int) -> dict:
        """Lấy thống kê của khách hàng"""
        # Số đơn hàng và đơn hàng gần nhất
        orders_query = """
            SELECT 
                COUNT(o.OrderID) as TotalOrders,
                MAX(o.OrderDate) as LastOrderDate,
                COALESCE(SUM(o.TotalAmount), 0) as TotalSpent
            FROM `Order` o
            WHERE o.CustomerID = %s
        """
        orders_result = await self._execute_one(orders_query, (customer_id,))
        
        return {
            "total_orders": orders_result["TotalOrders"] if orders_result else 0,
            "last_order_date": orders_result["LastOrderDate"] if orders_result else None,
            "total_spent": float(orders_result["TotalSpent"]) if orders_result else 0.0
        }
    
    async def get_all_with_stats(self, limit: int = 100, offset: int = 0) -> List[dict]:
        """Lấy tất cả khách hàng kèm thống kê"""
        # Query riêng cho từng customer để tránh vấn đề với GROUP BY
        customers_query = """
            SELECT c.*
            FROM Customer c
            ORDER BY c.FullName
            LIMIT %s OFFSET %s
        """
        customers = await self._execute_query(customers_query, (limit, offset))
        
        results = []
        for customer in customers:
            customer_id = customer["CustomerID"]
            
            # Lấy thống kê đơn hàng
            orders_query = """
                SELECT 
                    COUNT(o.OrderID) as TotalOrders,
                    MAX(o.OrderDate) as LastOrderDate,
                    COALESCE(SUM(o.TotalAmount), 0) as TotalSpent
                FROM `Order` o
                WHERE o.CustomerID = %s
            """
            orders_result = await self._execute_one(orders_query, (customer_id,))
            
            # Kết hợp dữ liệu
            customer_data = dict(customer)
            customer_data.update({
                "TotalOrders": orders_result["TotalOrders"] if orders_result else 0,
                "LastOrderDate": orders_result["LastOrderDate"] if orders_result else None,
                "TotalSpent": float(orders_result["TotalSpent"]) if orders_result else 0.0
            })
            results.append(customer_data)
        
        return results