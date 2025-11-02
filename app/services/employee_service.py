"""
Employee service - Business logic cho Employee
"""

from typing import List, Optional
from datetime import date
from app.models.employee import Employee, EmployeeSalary
from app.services.base_service import BaseService


class EmployeeService(BaseService):
    """Service cho Employee operations"""
    
    def __init__(self):
        super().__init__(Employee, "Employee")
    
    async def get_all_active(self) -> List[Employee]:
        """Lấy tất cả nhân viên đang hoạt động"""
        query = """
            SELECT e.*, p.PositionName 
            FROM Employee e
            JOIN Position p ON e.PositionID = p.PositionID
            WHERE e.IsActive = TRUE
            ORDER BY e.FullName
        """
        results = await self._execute_query(query)
        return [Employee.from_dict(row) for row in results]
    
    async def get_by_position(self, position_id: int) -> List[Employee]:
        """Lấy nhân viên theo chức vụ"""
        query = """
            SELECT e.*, p.PositionName 
            FROM Employee e
            JOIN Position p ON e.PositionID = p.PositionID
            WHERE e.PositionID = %s AND e.IsActive = TRUE
            ORDER BY e.FullName
        """
        results = await self._execute_query(query, (position_id,))
        return [Employee.from_dict(row) for row in results]
    
    async def get_by_status(self, is_active: bool) -> List[Employee]:
        """Lấy nhân viên theo trạng thái"""
        query = """
            SELECT e.*, p.PositionName 
            FROM Employee e
            JOIN Position p ON e.PositionID = p.PositionID
            WHERE e.IsActive = %s
            ORDER BY e.FullName
        """
        results = await self._execute_query(query, (is_active,))
        return [Employee.from_dict(row) for row in results]
    
    async def create_employee(
        self,
        full_name: str,
        phone: Optional[str],
        email: Optional[str],
        address: Optional[str],
        position_id: int,
        hire_date: date
    ) -> Employee:
        """Tạo nhân viên mới"""
        data = {
            "FullName": full_name,
            "Phone": phone,
            "Email": email,
            "Address": address,
            "PositionID": position_id,
            "HireDate": hire_date,
            "IsActive": True
        }
        return await self.create(data)
    
    async def deactivate_employee(self, employee_id: int) -> bool:
        """Vô hiệu hóa nhân viên"""
        data = {"IsActive": False}
        result = await self.update(employee_id, data)
        return result is not None
    
    async def get_monthly_salary(
        self, 
        employee_id: int, 
        month: int, 
        year: int
    ) -> Optional[EmployeeSalary]:
        """Lấy lương tháng của nhân viên"""
        query = """
            SELECT * FROM EmployeeSalary 
            WHERE EmployeeID = %s AND SalaryMonth = %s AND SalaryYear = %s
        """
        result = await self._execute_one(query, (employee_id, month, year))
        if result:
            return EmployeeSalary.from_dict(result)
        return None
    
    async def create_salary_record(
        self,
        employee_id: int,
        month: int,
        year: int,
        base_salary: float,
        hours_worked: float,
        hourly_pay: float
    ) -> EmployeeSalary:
        """Tạo bản ghi lương"""
        total_salary = base_salary + (hours_worked * hourly_pay)
        
        data = {
            "SalaryMonth": month,
            "SalaryYear": year,
            "EmployeeID": employee_id,
            "BaseSalary": base_salary,
            "HoursWorked": hours_worked,
            "HourlyPay": hourly_pay,
            "TotalSalary": total_salary
        }
        
        # Sử dụng raw SQL vì có composite primary key
        query = """
            INSERT INTO EmployeeSalary 
            (SalaryMonth, SalaryYear, EmployeeID, BaseSalary, HoursWorked, HourlyPay, TotalSalary)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        await self._execute_query(
            query, 
            (month, year, employee_id, base_salary, hours_worked, hourly_pay, total_salary),
            fetch=False
        )
        
        return await self.get_monthly_salary(employee_id, month, year)
    
    async def get_sales_ranking(self, month: int, year: int) -> List[dict]:
        """Lấy xếp hạng nhân viên theo doanh số"""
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
        results = await self._execute_query(query, (month, year))
        return results
    
    async def get_employee_orders(self, employee_id: int) -> List[dict]:
        """Lấy danh sách đơn hàng của nhân viên"""
        query = """
            SELECT 
                o.OrderID,
                o.OrderDate,
                o.TotalAmount,
                'completed' as Status,
                o.PaymentMethod,
                COALESCE(c.FullName, 'Khách lẻ') as CustomerName
            FROM `Order` o
            LEFT JOIN Customer c ON o.CustomerID = c.CustomerID
            WHERE o.EmployeeID = %s
            ORDER BY o.OrderDate DESC
        """
        results = await self._execute_query(query, (employee_id,))
        return results
    
    async def get_employee_sales_stats(self, employee_id: int) -> dict:
        """Lấy thống kê doanh số của nhân viên"""
        # Tổng doanh số và số đơn hàng
        total_query = """
            SELECT 
                COUNT(o.OrderID) as TotalOrders,
                COALESCE(SUM(o.TotalAmount), 0) as TotalSales
            FROM `Order` o
            WHERE o.EmployeeID = %s
        """
        total_result = await self._execute_one(total_query, (employee_id,))
        
        # Doanh số tháng này
        current_month_query = """
            SELECT 
                COUNT(o.OrderID) as MonthlyOrders,
                COALESCE(SUM(o.TotalAmount), 0) as MonthlySales
            FROM `Order` o
            WHERE o.EmployeeID = %s 
                AND MONTH(o.OrderDate) = MONTH(CURDATE())
                AND YEAR(o.OrderDate) = YEAR(CURDATE())
        """
        monthly_result = await self._execute_one(current_month_query, (employee_id,))
        
        return {
            "total_orders": total_result["TotalOrders"] if total_result else 0,
            "total_sales": float(total_result["TotalSales"]) if total_result else 0.0,
            "monthly_orders": monthly_result["MonthlyOrders"] if monthly_result else 0,
            "monthly_sales": float(monthly_result["MonthlySales"]) if monthly_result else 0.0
        }
    
    async def get_all_with_stats(self, limit: int = 100, offset: int = 0) -> List[dict]:
        """Lấy tất cả nhân viên kèm thống kê doanh số"""
        query = """
            SELECT 
                e.*,
                p.PositionName,
                COUNT(o.OrderID) as TotalOrders,
                COALESCE(SUM(o.TotalAmount), 0) as TotalSales
            FROM Employee e
            JOIN Position p ON e.PositionID = p.PositionID
            LEFT JOIN `Order` o ON e.EmployeeID = o.EmployeeID
            GROUP BY e.EmployeeID, e.FullName, e.Phone, e.Email, e.Address, 
                     e.PositionID, e.HireDate, e.IsActive, e.CreatedAt, e.UpdatedAt, p.PositionName
            ORDER BY e.FullName
            LIMIT %s OFFSET %s
        """
        results = await self._execute_query(query, (limit, offset))
        return results