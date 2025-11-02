"""
Position service - Business logic cho Position
"""

from typing import List, Optional
from app.models.position import Position
from app.services.base_service import BaseService


class PositionService(BaseService):
    """Service cho Position operations"""
    
    def __init__(self):
        super().__init__(Position, "Position")
    
    async def get_all_active(self) -> List[Position]:
        """Lấy tất cả chức vụ đang hoạt động"""
        query = "SELECT * FROM Position ORDER BY PositionName"
        results = await self._execute_query(query)
        return [Position.from_dict(row) for row in results]
    
    async def get_by_name(self, position_name: str) -> Optional[Position]:
        """Lấy chức vụ theo tên"""
        query = "SELECT * FROM Position WHERE PositionName = %s"
        result = await self._execute_one(query, (position_name,))
        if result:
            return Position.from_dict(result)
        return None
    
    async def create_position(
        self, 
        position_name: str, 
        base_salary: float, 
        hourly_rate: float
    ) -> Position:
        """Tạo chức vụ mới"""
        data = {
            "PositionName": position_name,
            "BaseSalary": base_salary,
            "HourlyRate": hourly_rate
        }
        return await self.create(data)
    
    async def update_salary(
        self, 
        position_id: int, 
        base_salary: float, 
        hourly_rate: float
    ) -> Optional[Position]:
        """Cập nhật lương cho chức vụ"""
        data = {
            "BaseSalary": base_salary,
            "HourlyRate": hourly_rate
        }
        return await self.update(position_id, data)
    
    async def get_employees_count(self, position_id: int) -> int:
        """Đếm số nhân viên trong chức vụ"""
        query = "SELECT COUNT(*) as count FROM Employee WHERE PositionID = %s AND IsActive = TRUE"
        result = await self._execute_scalar(query, (position_id,))
        return result or 0
