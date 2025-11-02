"""
Base service class với common operations
"""

import logging
from typing import Any, Dict, List, Optional, Type, TypeVar, Tuple
from abc import ABC, abstractmethod

from app.core.database import DatabaseOperations

logger = logging.getLogger(__name__)

T = TypeVar('T')


class BaseService(ABC):
    """Base service class với common CRUD operations"""
    
    def __init__(self, model_class: Type[T], table_name: str):
        self.model_class = model_class
        self.table_name = table_name
    
    def _get_table_name(self) -> str:
        """Get table name with proper escaping for reserved words"""
        return f"`{self.table_name}`" if self.table_name in ['Order'] else self.table_name
    
    async def get_all(self, limit: Optional[int] = None, offset: int = 0) -> List[T]:
        """Lấy tất cả records"""
        query = f"SELECT * FROM {self._get_table_name()}"
        if limit:
            query += f" LIMIT {limit} OFFSET {offset}"
        
        results = await DatabaseOperations.execute_query(query)
        return [self.model_class.from_dict(row) for row in results]
    
    async def get_by_id(self, id_value: Any) -> Optional[T]:
        """Lấy record theo ID"""
        # Tìm primary key column
        pk_column = self._get_primary_key_column()
        query = f"SELECT * FROM {self._get_table_name()} WHERE {pk_column} = %s"
        
        result = await DatabaseOperations.execute_one(query, (id_value,))
        if result:
            return self.model_class.from_dict(result)
        return None
    
    async def create(self, data: Dict[str, Any]) -> T:
        """Tạo record mới"""
        # Convert snake_case to PascalCase for database columns
        db_columns = []
        values = []
        
        for key, value in data.items():
            db_column = self._convert_to_db_column(key)
            db_columns.append(db_column)
            values.append(value)
        
        placeholders = ', '.join(['%s'] * len(db_columns))
        
        query = f"""
            INSERT INTO {self._get_table_name()} ({', '.join(db_columns)})
            VALUES ({placeholders})
        """
        
        try:
            # Log query để debug
            logger.info(f"Creating {self.table_name} with query: {query}")
            logger.info(f"Values: {values}")
            
            # Thực hiện INSERT
            result = await DatabaseOperations.execute_query(query, tuple(values), fetch=False)
            logger.info(f"INSERT result: {result}")
            
            # Lấy ID của record vừa tạo
            pk_column = self._get_primary_key_column()
            last_id = await DatabaseOperations.execute_scalar("SELECT LAST_INSERT_ID()")
            logger.info(f"LAST_INSERT_ID(): {last_id}")
            
            if not last_id or last_id == 0:
                # Thử cách khác để lấy ID
                logger.warning("LAST_INSERT_ID() returned None/0, trying alternative method")
                
                # Lấy record cuối cùng được tạo
                max_id_query = f"SELECT MAX({pk_column}) FROM {self._get_table_name()}"
                max_id = await DatabaseOperations.execute_scalar(max_id_query)
                logger.info(f"MAX ID: {max_id}")
                
                if max_id:
                    last_id = max_id
                else:
                    raise Exception(f"Failed to get ID for new {self.table_name} record")
            
            # Lấy record vừa tạo
            new_record = await self.get_by_id(last_id)
            if not new_record:
                raise Exception(f"Failed to retrieve created {self.table_name} record with ID {last_id}")
            
            logger.info(f"Successfully created {self.table_name} with ID: {last_id}")
            return new_record
            
        except Exception as e:
            logger.error(f"Error creating {self.table_name}: {e}")
            logger.error(f"Query: {query}")
            logger.error(f"Values: {values}")
            raise
    
    async def update(self, id_value: Any, data: Dict[str, Any]) -> Optional[T]:
        """Cập nhật record"""
        pk_column = self._get_primary_key_column()
        
        set_clauses = []
        values = []
        
        for key, value in data.items():
            if key != pk_column:  # Không update primary key
                db_column = self._convert_to_db_column(key)
                set_clauses.append(f"{db_column} = %s")
                values.append(value)
        
        if not set_clauses:
            return await self.get_by_id(id_value)
        
        values.append(id_value)
        query = f"""
            UPDATE {self._get_table_name()}
            SET {', '.join(set_clauses)}
            WHERE {pk_column} = %s
        """
        
        await DatabaseOperations.execute_query(query, tuple(values), fetch=False)
        return await self.get_by_id(id_value)
    
    async def delete(self, id_value: Any) -> bool:
        """Xóa record"""
        pk_column = self._get_primary_key_column()
        query = f"DELETE FROM {self._get_table_name()} WHERE {pk_column} = %s"
        
        try:
            await DatabaseOperations.execute_query(query, (id_value,), fetch=False)
            return True
        except Exception as e:
            logger.error(f"Delete error: {e}")
            return False
    
    async def count(self) -> int:
        """Đếm số lượng records"""
        query = f"SELECT COUNT(*) as count FROM {self._get_table_name()}"
        result = await DatabaseOperations.execute_scalar(query)
        return result or 0
    
    async def search(self, search_term: str, columns: List[str]) -> List[T]:
        """Tìm kiếm trong các columns"""
        if not columns:
            return []
        
        conditions = []
        params = []
        
        for column in columns:
            conditions.append(f"{column} LIKE %s")
            params.append(f"%{search_term}%")
        
        query = f"""
            SELECT * FROM {self._get_table_name()}
            WHERE {' OR '.join(conditions)}
        """
        
        results = await DatabaseOperations.execute_query(query, tuple(params))
        return [self.model_class.from_dict(row) for row in results]
    
    def _get_primary_key_column(self) -> str:
        """Lấy tên primary key column"""
        # Mapping cho các table
        pk_mapping = {
            'Position': 'PositionID',
            'Employee': 'EmployeeID',
            'Customer': 'CustomerID',
            'Supplier': 'SupplierID',
            'Category': 'CategoryID',
            'Product': 'ProductID',
            'Warehouse': 'WarehouseID',
            'Counter': 'CounterID',
            'Order': 'OrderID',
            'Display': 'CounterID',  # Composite key, use first part
            'Inventory': 'ProductID',  # Composite key, use first part
            'OrderDetail': 'OrderID',  # Composite key, use first part
            'ManageProduct': 'EmployeeID',  # Composite key, use first part
        }
        
        return pk_mapping.get(self.table_name, 'id')
    
    def _convert_to_db_column(self, field_name: str) -> str:
        """Convert snake_case field name to PascalCase database column name"""
        # Mapping for common field conversions
        field_mapping = {
            'product_id': 'ProductID',
            'product_name': 'ProductName',
            'purchase_price': 'PurchasePrice',
            'selling_price': 'SellingPrice',
            'supplier_id': 'SupplierID',
            'category_id': 'CategoryID',
            'expiry_days': 'ExpiryDays',
            'is_active': 'IsActive',
            'created_at': 'CreatedAt',
            'updated_at': 'UpdatedAt',
            'employee_id': 'EmployeeID',
            'full_name': 'FullName',
            'phone': 'Phone',
            'email': 'Email',
            'address': 'Address',
            'position_id': 'PositionID',
            'hire_date': 'HireDate',
            'salary': 'Salary',
            'customer_id': 'CustomerID',
            'total_spent': 'TotalSpent',
            'customer_rank': 'CustomerRank',
            'supplier_name': 'SupplierName',
            'contact_person': 'ContactPerson',
            'total_revenue': 'TotalRevenue',
            'category_name': 'CategoryName',
            'warehouse_id': 'WarehouseID',
            'warehouse_name': 'WarehouseName',
            'location': 'Location',
            'counter_id': 'CounterID',
            'counter_name': 'CounterName',
            'order_id': 'OrderID',
            'order_date': 'OrderDate',
            'total_amount': 'TotalAmount',
            'quantity_sold': 'QuantitySold',
            'unit_price': 'UnitPrice',
            'subtotal': 'Subtotal',
            'quantity': 'Quantity',
            'current_display_qty': 'CurrentDisplayQty',
            'max_display_qty': 'MaxDisplayQty',
            'low_stock_threshold': 'LowStockThreshold',
            'discount_percentage': 'DiscountPercentage',
            'expiry_days_threshold': 'ExpiryDaysThreshold',
            'order_id': 'OrderID',
            'order_date': 'OrderDate',
            'total_amount': 'TotalAmount',
            'payment_method': 'PaymentMethod',
            'status': 'Status',
            'quantity_sold': 'QuantitySold',
            'unit_price': 'UnitPrice',
            'subtotal': 'Subtotal',
            'counter_id': 'CounterID',
            'product_id': 'ProductID',
            'max_display_qty': 'MaxDisplayQty',
            'current_display_qty': 'CurrentDisplayQty',
            'display_position': 'DisplayPosition',
            'last_restocked': 'LastRestocked'
        }
        
        return field_mapping.get(field_name, field_name)
    
    async def _execute_query(
        self, 
        query: str, 
        params: Optional[Tuple] = None,
        fetch: bool = True
    ) -> List[Dict[str, Any]]:
        """Thực thi query và trả về kết quả"""
        return await DatabaseOperations.execute_query(query, params, fetch)
    
    async def _execute_one(
        self, 
        query: str, 
        params: Optional[Tuple] = None
    ) -> Optional[Dict[str, Any]]:
        """Thực thi query và trả về một kết quả"""
        return await DatabaseOperations.execute_one(query, params)
    
    async def _execute_scalar(
        self, 
        query: str, 
        params: Optional[Tuple] = None
    ) -> Any:
        """Thực thi query và trả về scalar value"""
        return await DatabaseOperations.execute_scalar(query, params)
