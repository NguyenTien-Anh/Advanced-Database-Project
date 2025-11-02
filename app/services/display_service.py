"""
Display service - Business logic cho Display
"""

from typing import List, Optional
from app.models.display import Display
from app.services.base_service import BaseService


class DisplayService(BaseService):
    """Service cho Display operations"""
    
    def __init__(self):
        super().__init__(Display, "Display")
    
    async def get_all(self, limit: Optional[int] = None, offset: int = 0) -> List[dict]:
        """Lấy tất cả trưng bày với thông tin quầy và sản phẩm"""
        query = """
            SELECT 
                d.CounterID as counter_id,
                d.ProductID as product_id,
                d.MaxDisplayQty as max_display_qty,
                d.CurrentDisplayQty as current_display_qty,
                d.DisplayPosition as display_position,
                d.LastRestocked as last_restocked,
                c.CounterName as counter_name,
                c.Location as counter_location,
                p.ProductName as product_name,
                p.CategoryID as category_id,
                cat.CategoryName as category_name,
                p.SellingPrice as selling_price,
                COALESCE((
                    SELECT SUM(od.QuantitySold)
                    FROM OrderDetail od
                    JOIN `Order` o ON od.OrderID = o.OrderID
                    WHERE od.ProductID = p.ProductID
                    AND DATE(o.OrderDate) = CURDATE()
                ), 0) as daily_sales
            FROM Display d
            JOIN Counter c ON d.CounterID = c.CounterID
            JOIN Product p ON d.ProductID = p.ProductID
            JOIN Category cat ON p.CategoryID = cat.CategoryID
            WHERE p.IsActive = TRUE AND c.IsActive = TRUE
            ORDER BY c.CounterName, p.ProductName
        """
        
        if limit:
            query += f" LIMIT {limit} OFFSET {offset}"
        
        results = await self._execute_query(query)
        return results
    
    async def create(self, data: dict) -> Display:
        """Override create method for composite primary key"""
        # Handle restock_qty - convert to current_display_qty
        restock_qty = data.pop('restock_qty', 0)
        data['current_display_qty'] = restock_qty
        
        # Convert snake_case to PascalCase for database columns
        db_columns = []
        values = []
        
        for key, value in data.items():
            db_column = self._convert_to_db_column(key)
            db_columns.append(db_column)
            values.append(value)
        
        placeholders = ', '.join(['%s'] * len(db_columns))
        
        query = f"""
            INSERT INTO {self.table_name} ({', '.join(db_columns)})
            VALUES ({placeholders})
        """
        
        await self._execute_query(query, tuple(values), fetch=False)
        
        # For composite key, return the created record
        counter_id = data.get('counter_id')
        product_id = data.get('product_id')
        if counter_id and product_id:
            result = await self._execute_one(
                "SELECT * FROM Display WHERE CounterID = %s AND ProductID = %s",
                (counter_id, product_id)
            )
            if result:
                return Display.from_dict(result)
        
        # Fallback - return the data as Display object
        return Display.from_dict(data)
    
    async def get_counter_products(self, counter_id: int) -> List[Display]:
        """Lấy sản phẩm trưng bày tại quầy"""
        query = """
            SELECT d.*, p.ProductName, p.SellingPrice, c.CategoryName
            FROM Display d
            JOIN Product p ON d.ProductID = p.ProductID
            JOIN Category c ON p.CategoryID = c.CategoryID
            WHERE d.CounterID = %s AND p.IsActive = TRUE
            ORDER BY d.CurrentDisplayQty ASC
        """
        results = await self._execute_query(query, (counter_id,))
        return [Display.from_dict(row) for row in results]
    
    async def get_product_displays(self, product_id: int) -> List[Display]:
        """Lấy các quầy trưng bày sản phẩm"""
        query = """
            SELECT d.*, c.CounterName, c.Location
            FROM Display d
            JOIN Counter c ON d.CounterID = c.CounterID
            WHERE d.ProductID = %s AND c.IsActive = TRUE
            ORDER BY d.CurrentDisplayQty DESC
        """
        results = await self._execute_query(query, (product_id,))
        return [Display.from_dict(row) for row in results]
    
    async def restock_product(self, counter_id: int, product_id: int, quantity: int) -> bool:
        """Bổ sung hàng lên quầy từ kho"""
        if quantity <= 0:
            return False
        
        # Kiểm tra số lượng trong kho
        inventory_query = """
            SELECT COALESCE(SUM(i.Quantity), 0) as total_stock
            FROM Inventory i
            WHERE i.ProductID = %s
        """
        total_stock = await self._execute_scalar(inventory_query, (product_id,))
        
        if total_stock < quantity:
            return False  # Không đủ hàng trong kho
        
        # Lấy thông tin display hiện tại
        display = await self._execute_one(
            "SELECT * FROM Display WHERE CounterID = %s AND ProductID = %s",
            (counter_id, product_id)
        )
        
        if not display:
            return False
        
        current_qty = display["CurrentDisplayQty"]
        max_qty = display["MaxDisplayQty"]
        
        # Kiểm tra không vượt quá max display quantity
        new_qty = min(current_qty + quantity, max_qty)
        actual_restock = new_qty - current_qty
        
        if actual_restock <= 0:
            return False
        
        # Cập nhật display quantity
        update_display_query = """
            UPDATE Display 
            SET CurrentDisplayQty = %s, LastRestocked = NOW()
            WHERE CounterID = %s AND ProductID = %s
        """
        await self._execute_query(update_display_query, (new_qty, counter_id, product_id), fetch=False)
        
        # Giảm quantity trong kho (lấy từ kho đầu tiên có hàng)
        warehouse_query = """
            SELECT WarehouseID, Quantity 
            FROM Inventory 
            WHERE ProductID = %s AND Quantity > 0 
            ORDER BY Quantity DESC 
            LIMIT 1
        """
        warehouse = await self._execute_one(warehouse_query, (product_id,))
        
        if warehouse:
            from app.services.inventory_service import InventoryService
            inventory_service = InventoryService()
            await inventory_service.remove_stock(
                product_id, 
                warehouse["WarehouseID"], 
                actual_restock
            )
        
        return True
    
    async def sell_product(self, counter_id: int, product_id: int, quantity: int, unit_price: float = 0) -> bool:
        """Bán sản phẩm từ quầy"""
        if quantity <= 0:
            return False
        
        # Lấy thông tin display hiện tại
        display = await self._execute_one(
            "SELECT * FROM Display WHERE CounterID = %s AND ProductID = %s",
            (counter_id, product_id)
        )
        
        if not display:
            return False
        
        current_qty = display["CurrentDisplayQty"]
        
        if current_qty < quantity:
            return False  # Không đủ hàng trên quầy
        
        # Cập nhật display quantity
        new_qty = current_qty - quantity
        update_query = """
            UPDATE Display 
            SET CurrentDisplayQty = %s
            WHERE CounterID = %s AND ProductID = %s
        """
        await self._execute_query(update_query, (new_qty, counter_id, product_id), fetch=False)
        
        # TODO: Có thể thêm logic tạo Order và OrderDetail ở đây nếu cần
        # Hiện tại chỉ cập nhật số lượng trên quầy
        
        return True
    
    async def get_low_stock_displays(self) -> List[dict]:
        """Lấy sản phẩm sắp hết trên quầy"""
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
        results = await self._execute_query(query)
        return results
    
    async def get_out_of_stock_in_warehouse(self) -> List[dict]:
        """Lấy sản phẩm hết hàng trong kho nhưng còn trên quầy"""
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
        results = await self._execute_query(query)
        return results
    
    async def get_dashboard_data_optimized(self) -> dict:
        """Lấy tất cả dữ liệu dashboard trong 1 truy vấn SQL tối ưu"""
        
        # Truy vấn tổng hợp tất cả dữ liệu cần thiết
        query = """
            -- Lấy dữ liệu displays với thông tin chi tiết
            SELECT 
                'display' as data_type,
                d.CounterID as counter_id,
                d.ProductID as product_id,
                d.MaxDisplayQty as max_display_qty,
                d.CurrentDisplayQty as current_display_qty,
                d.DisplayPosition as display_position,
                d.LastRestocked as last_restocked,
                c.CounterName as counter_name,
                c.Location as counter_location,
                p.ProductName as product_name,
                p.CategoryID as category_id,
                cat.CategoryName as category_name,
                p.SellingPrice as selling_price,
                COALESCE((
                    SELECT SUM(od.QuantitySold)
                    FROM OrderDetail od
                    JOIN `Order` o ON od.OrderID = o.OrderID
                    WHERE od.ProductID = p.ProductID
                    AND DATE(o.OrderDate) = CURDATE()
                ), 0) as daily_sales,
                NULL as product_description,
                NULL as product_unit,
                NULL as product_cost_price,
                NULL as product_is_active,
                NULL as category_description,
                NULL as category_is_active
            FROM Display d
            JOIN Counter c ON d.CounterID = c.CounterID
            JOIN Product p ON d.ProductID = p.ProductID
            JOIN Category cat ON p.CategoryID = cat.CategoryID
            WHERE p.IsActive = TRUE AND c.IsActive = TRUE
            
            UNION ALL
            
            -- Lấy tất cả counters
            SELECT 
                'counter' as data_type,
                c.CounterID as counter_id,
                NULL as product_id,
                NULL as max_display_qty,
                NULL as current_display_qty,
                NULL as display_position,
                NULL as last_restocked,
                c.CounterName as counter_name,
                c.Location as counter_location,
                NULL as product_name,
                NULL as category_id,
                NULL as category_name,
                NULL as selling_price,
                NULL as daily_sales,
                NULL as product_description,
                NULL as product_unit,
                NULL as product_cost_price,
                NULL as product_is_active,
                NULL as category_description,
                c.IsActive as category_is_active
            FROM Counter c
            WHERE c.IsActive = TRUE
            
            UNION ALL
            
            -- Lấy tất cả products
            SELECT 
                'product' as data_type,
                NULL as counter_id,
                p.ProductID as product_id,
                NULL as max_display_qty,
                NULL as current_display_qty,
                NULL as display_position,
                NULL as last_restocked,
                NULL as counter_name,
                NULL as counter_location,
                p.ProductName as product_name,
                p.CategoryID as category_id,
                cat.CategoryName as category_name,
                p.SellingPrice as selling_price,
                NULL as daily_sales,
                p.Description as product_description,
                NULL as product_unit,
                p.PurchasePrice as product_cost_price,
                p.IsActive as product_is_active,
                NULL as category_description,
                NULL as category_is_active
            FROM Product p
            JOIN Category cat ON p.CategoryID = cat.CategoryID
            WHERE p.IsActive = TRUE
            
            UNION ALL
            
            -- Lấy tất cả categories
            SELECT 
                'category' as data_type,
                NULL as counter_id,
                NULL as product_id,
                NULL as max_display_qty,
                NULL as current_display_qty,
                NULL as display_position,
                NULL as last_restocked,
                NULL as counter_name,
                NULL as counter_location,
                NULL as product_name,
                cat.CategoryID as category_id,
                cat.CategoryName as category_name,
                NULL as selling_price,
                NULL as daily_sales,
                NULL as product_description,
                NULL as product_unit,
                NULL as product_cost_price,
                NULL as product_is_active,
                cat.Description as category_description,
                TRUE as category_is_active
            FROM Category cat
            
            ORDER BY data_type, counter_id, product_id
        """
        
        results = await self._execute_query(query)
        
        # Phân loại dữ liệu theo type
        displays = []
        counters = []
        products = []
        categories = []
        
        for row in results:
            if row['data_type'] == 'display':
                displays.append({
                    'counter_id': row['counter_id'],
                    'product_id': row['product_id'],
                    'max_display_qty': row['max_display_qty'],
                    'current_display_qty': row['current_display_qty'],
                    'display_position': row['display_position'],
                    'last_restocked': row['last_restocked'],
                    'counter_name': row['counter_name'],
                    'counter_location': row['counter_location'],
                    'product_name': row['product_name'],
                    'category_id': row['category_id'],
                    'category_name': row['category_name'],
                    'selling_price': row['selling_price'],
                    'daily_sales': row['daily_sales']
                })
            elif row['data_type'] == 'counter':
                counters.append({
                    'counter_id': row['counter_id'],
                    'counter_name': row['counter_name'],
                    'location': row['counter_location'],
                    'is_active': row['category_is_active']
                })
            elif row['data_type'] == 'product':
                products.append({
                    'product_id': row['product_id'],
                    'product_name': row['product_name'],
                    'category_id': row['category_id'],
                    'category_name': row['category_name'],
                    'description': row['product_description'],
                    'purchase_price': row['product_cost_price'],
                    'selling_price': row['selling_price'],
                    'is_active': row['product_is_active']
                })
            elif row['data_type'] == 'category':
                categories.append({
                    'category_id': row['category_id'],
                    'category_name': row['category_name'],
                    'description': row['category_description'],
                    'is_active': True  # Category luôn active vì không có cột IsActive
                })
        
        return {
            "displays": displays,
            "counters": counters,
            "products": products,
            "categories": categories
        }