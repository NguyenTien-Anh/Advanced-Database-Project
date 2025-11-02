"""
UI endpoints for CRUD operations
"""

from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from app.core.database import get_db
import json

router = APIRouter(tags=["UI"])

# Setup templates
templates = Jinja2Templates(directory="app/templates")

@router.get("/", response_class=HTMLResponse)
async def home_page(request: Request):
    """Home page"""
    return templates.TemplateResponse("index.html", {"request": request})

# Define available tables and their schemas
TABLE_SCHEMAS = {
    "customers": {
        "name": "Khách hàng",
        "endpoint": "/customers",
        "fields": [
            {"name": "fullname", "label": "Họ tên", "type": "text", "required": True},
            {"name": "phone", "label": "Số điện thoại", "type": "text", "required": True},
            {"name": "address", "label": "Địa chỉ", "type": "text", "required": True}
        ]
    },
    "products": {
        "name": "Sản phẩm",
        "endpoint": "/products",
        "fields": [
            {"name": "name", "label": "Tên sản phẩm", "type": "text", "required": True},
            {"name": "purchase_price", "label": "Giá mua", "type": "number", "required": True},
            {"name": "selling_price", "label": "Giá bán", "type": "number", "required": True},
            {"name": "supplier_id", "label": "Nhà cung cấp", "type": "select", "required": True, "options": []},
            {"name": "category_id", "label": "Danh mục", "type": "select", "required": True, "options": []},
            {"name": "shelf_life", "label": "Hạn sử dụng (ngày)", "type": "number", "required": True}
        ]
    },
    "suppliers": {
        "name": "Nhà cung cấp",
        "endpoint": "/suppliers",
        "fields": [
            {"name": "name", "label": "Tên nhà cung cấp", "type": "text", "required": True}
        ]
    },
    "employees": {
        "name": "Nhân viên",
        "endpoint": "/employees",
        "fields": [
            {"name": "fullname", "label": "Họ tên", "type": "text", "required": True},
            {"name": "position_id", "label": "Chức vụ", "type": "select", "required": True, "options": []}
        ]
    }
}

@router.get("/ui/crud", response_class=HTMLResponse)
async def crud_interface(request: Request):
    """Main CRUD interface page"""
    return templates.TemplateResponse("crud.html", {
        "request": request,
        "tables": TABLE_SCHEMAS
    })

@router.get("/ui/refill", response_class=HTMLResponse)
async def refill_interface(request: Request):
    """Refill interface page"""
    return templates.TemplateResponse("refill.html", {"request": request})

@router.get("/ui/search", response_class=HTMLResponse)
async def search_interface(request: Request):
    """Search interface page"""
    return templates.TemplateResponse("search.html", {"request": request})

@router.get("/ui/api/tables")
async def get_tables():
    """Get available tables"""
    return {"tables": TABLE_SCHEMAS}

@router.get("/ui/api/suppliers")
async def get_suppliers():
    """Get suppliers for dropdown"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT SupplierID as id, SupplierName as name FROM Supplier ORDER BY SupplierName")
            return {"suppliers": cur.fetchall()}

@router.get("/ui/api/categories")
async def get_categories():
    """Get categories for dropdown"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT CategoryID as id, CategoryName as name FROM Category ORDER BY CategoryName")
            return {"categories": cur.fetchall()}

@router.get("/ui/api/positions")
async def get_positions():
    """Get positions for dropdown"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT PositionID as id, PositionName as name FROM `Position` ORDER BY PositionName")
            return {"positions": cur.fetchall()}

@router.get("/ui/api/tables/{table_name}/data")
async def get_table_data(table_name: str):
    """Get data for a specific table"""
    if table_name not in TABLE_SCHEMAS:
        raise HTTPException(status_code=404, detail="Table not found")
    
    endpoint = TABLE_SCHEMAS[table_name]["endpoint"]
    
    with get_db() as conn:
        with conn.cursor() as cur:
            if table_name == "customers":
                cur.execute("SELECT CustomerID as id, FullName as fullname, Phone as phone, Address as address FROM Customer")
            elif table_name == "products":
                cur.execute("""
                    SELECT p.ProductID as id, p.ProductName as name, p.PurchasePrice as purchase_price, 
                           p.SellingPrice as selling_price, s.SupplierName as supplier_name, 
                           c.CategoryName as category_name, p.ShelfLifeDays as shelf_life
                    FROM Product p
                    LEFT JOIN Supplier s ON s.SupplierID = p.SupplierID
                    LEFT JOIN Category c ON c.CategoryID = p.CategoryID
                """)
            elif table_name == "suppliers":
                cur.execute("SELECT SupplierID as id, SupplierName as name FROM Supplier")
            elif table_name == "employees":
                cur.execute("""
                    SELECT e.EmployeeID as id, e.FullName as fullname, 
                           p.PositionName as position_name, e.PositionID as position_id
                    FROM Employee e
                    LEFT JOIN `Position` p ON p.PositionID = e.PositionID
                """)
            
            results = cur.fetchall()
            return {"data": results}

@router.post("/ui/api/tables/{table_name}/create")
async def create_table_item(table_name: str, data: dict):
    """Create new item in table"""
    if table_name not in TABLE_SCHEMAS:
        raise HTTPException(status_code=404, detail="Table not found")
    
    with get_db() as conn:
        with conn.cursor() as cur:
            try:
                if table_name == "customers":
                    cur.execute("""
                        INSERT INTO Customer (FullName, Phone, Address)
                        VALUES (%s, %s, %s)
                    """, (data["fullname"], data["phone"], data["address"]))
                elif table_name == "products":
                    cur.execute("""
                        INSERT INTO Product (ProductName, PurchasePrice, SellingPrice, SupplierID, CategoryID, ShelfLifeDays)
                        VALUES (%s, %s, %s, %s, %s, %s)
                    """, (data["name"], data["purchase_price"], data["selling_price"], 
                          data["supplier_id"], data["category_id"], data["shelf_life"]))
                elif table_name == "suppliers":
                    cur.execute("INSERT INTO Supplier (SupplierName) VALUES (%s)", (data["name"],))
                elif table_name == "employees":
                    cur.execute("INSERT INTO Employee (FullName, PositionID) VALUES (%s, %s)", (data["fullname"], data["position_id"]))
                
                conn.commit()
                return {"status": "created", "message": "Tạo mới thành công"}
            except Exception as e:
                conn.rollback()
                raise HTTPException(status_code=400, detail=str(e))

@router.put("/ui/api/tables/{table_name}/{item_id}")
async def update_table_item(table_name: str, item_id: int, data: dict):
    """Update item in table"""
    if table_name not in TABLE_SCHEMAS:
        raise HTTPException(status_code=404, detail="Table not found")
    
    with get_db() as conn:
        with conn.cursor() as cur:
            try:
                if table_name == "customers":
                    cur.execute("""
                        UPDATE Customer SET FullName=%s, Phone=%s, Address=%s
                        WHERE CustomerID=%s
                    """, (data["fullname"], data["phone"], data["address"], item_id))
                elif table_name == "products":
                    cur.execute("""
                        UPDATE Product SET ProductName=%s, PurchasePrice=%s, SellingPrice=%s,
                        SupplierID=%s, CategoryID=%s, ShelfLifeDays=%s
                        WHERE ProductID=%s
                    """, (data["name"], data["purchase_price"], data["selling_price"], 
                          data["supplier_id"], data["category_id"], data["shelf_life"], item_id))
                elif table_name == "suppliers":
                    cur.execute("UPDATE Supplier SET SupplierName=%s WHERE SupplierID=%s", 
                               (data["name"], item_id))
                elif table_name == "employees":
                    cur.execute("UPDATE Employee SET FullName=%s, PositionID=%s WHERE EmployeeID=%s", 
                               (data["fullname"], data["position_id"], item_id))
                
                conn.commit()
                return {"status": "updated", "message": "Cập nhật thành công"}
            except Exception as e:
                conn.rollback()
                raise HTTPException(status_code=400, detail=str(e))

@router.delete("/ui/api/tables/{table_name}/{item_id}")
async def delete_table_item(table_name: str, item_id: int):
    """Delete item from table"""
    if table_name not in TABLE_SCHEMAS:
        raise HTTPException(status_code=404, detail="Table not found")
    
    with get_db() as conn:
        with conn.cursor() as cur:
            try:
                if table_name == "customers":
                    cur.execute("DELETE FROM Customer WHERE CustomerID=%s", (item_id,))
                elif table_name == "products":
                    cur.execute("DELETE FROM Product WHERE ProductID=%s", (item_id,))
                elif table_name == "suppliers":
                    cur.execute("DELETE FROM Supplier WHERE SupplierID=%s", (item_id,))
                elif table_name == "employees":
                    cur.execute("DELETE FROM Employee WHERE EmployeeID=%s", (item_id,))
                
                conn.commit()
                return {"status": "deleted", "message": "Xóa thành công"}
            except Exception as e:
                conn.rollback()
                raise HTTPException(status_code=400, detail=str(e))

# ========== NEW ENDPOINTS FOR MISSING FEATURES ==========

@router.get("/ui/api/refill")
async def get_refill_data():
    """Get data for refill operations"""
    with get_db() as conn:
        with conn.cursor() as cur:
            # Get products with low stock on display
            cur.callproc("sp_restock_alerts")
            alerts = cur.fetchall()
            
            # Get counters
            cur.execute("SELECT CounterID, CounterName, CategoryID FROM Counter ORDER BY CounterName")
            counters = cur.fetchall()
            
            # Get warehouses
            cur.execute("SELECT WarehouseID, WarehouseName FROM Warehouse ORDER BY WarehouseName")
            warehouses = cur.fetchall()
            
            return {
                "alerts": alerts,
                "counters": counters,
                "warehouses": warehouses
            }

@router.post("/ui/api/refill")
async def refill_display(data: dict):
    """Refill display from warehouse"""
    with get_db() as conn:
        with conn.cursor() as cur:
            try:
                cur.callproc("sp_refill_display", [
                    data["product_id"],
                    data["counter_id"], 
                    data["warehouse_id"],
                    data["quantity"]
                ])
                conn.commit()
                return {"status": "success", "message": "Bổ sung hàng thành công"}
            except Exception as e:
                conn.rollback()
                raise HTTPException(status_code=400, detail=str(e))

@router.get("/ui/api/search/products")
async def search_products(q: str = ""):
    """Search products by name or ID"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT p.ProductID, p.ProductName, p.SellingPrice, 
                       c.CategoryName, s.SupplierName,
                       fn_total_display_qty(p.ProductID) as OnDisplay,
                       fn_total_warehouse_qty(p.ProductID, NULL) as InWarehouse
                FROM Product p
                LEFT JOIN Category c ON c.CategoryID = p.CategoryID
                LEFT JOIN Supplier s ON s.SupplierID = p.SupplierID
                WHERE p.ProductName LIKE %s OR p.ProductID LIKE %s
                ORDER BY p.ProductName
            """, (f"%{q}%", f"%{q}%"))
            return {"products": cur.fetchall()}

@router.get("/ui/api/search/customers")
async def search_customers(q: str = ""):
    """Search customers by name, phone, or address"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT CustomerID, FullName, Phone, Address
                FROM Customer
                WHERE FullName LIKE %s OR Phone LIKE %s OR Address LIKE %s
                ORDER BY FullName
            """, (f"%{q}%", f"%{q}%", f"%{q}%"))
            return {"customers": cur.fetchall()}

@router.get("/ui/api/search/suppliers")
async def search_suppliers(q: str = ""):
    """Search suppliers by name"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT SupplierID, SupplierName
                FROM Supplier
                WHERE SupplierName LIKE %s
                ORDER BY SupplierName
            """, (f"%{q}%",))
            return {"suppliers": cur.fetchall()}

@router.get("/ui/api/search/employees")
async def search_employees(q: str = ""):
    """Search employees by name or position"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT e.EmployeeID, e.FullName, p.PositionName
                FROM Employee e
                LEFT JOIN `Position` p ON p.PositionID = e.PositionID
                WHERE e.FullName LIKE %s OR p.PositionName LIKE %s
                ORDER BY e.FullName
            """, (f"%{q}%", f"%{q}%"))
            return {"employees": cur.fetchall()}

@router.get("/ui/api/search/orders")
async def search_orders(q: str = ""):
    """Search orders by ID, customer name, or date"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT o.OrderID, o.OrderDate, c.FullName as CustomerName,
                       COALESCE(SUM(od.QuantitySold * od.UnitPrice), 0) as TotalAmount
                FROM `Order` o
                LEFT JOIN Customer c ON c.CustomerID = o.CustomerID
                LEFT JOIN OrderDetail od ON od.OrderID = o.OrderID
                WHERE o.OrderID LIKE %s OR c.FullName LIKE %s OR o.OrderDate LIKE %s
                GROUP BY o.OrderID, o.OrderDate, c.FullName
                ORDER BY o.OrderDate DESC
            """, (f"%{q}%", f"%{q}%", f"%{q}%"))
            return {"orders": cur.fetchall()}

@router.get("/ui/api/search/universal")
async def universal_search(q: str = ""):
    """Universal search across all entities"""
    if not q or len(q) < 2:
        return {"results": []}
    
    with get_db() as conn:
        with conn.cursor() as cur:
            results = []
            
            # Search products
            cur.execute("""
                SELECT 'product' as type, ProductID as id, ProductName as name, 
                       CONCAT('Sản phẩm: ', ProductName) as display_name,
                       CONCAT('Giá: ', FORMAT(SellingPrice, 0), ' VNĐ') as details
                FROM Product
                WHERE ProductName LIKE %s
                LIMIT 5
            """, (f"%{q}%",))
            results.extend([{**row, 'type': 'product'} for row in cur.fetchall()])
            
            # Search customers
            cur.execute("""
                SELECT 'customer' as type, CustomerID as id, FullName as name,
                       CONCAT('Khách hàng: ', FullName) as display_name,
                       CONCAT('ĐT: ', Phone, ' - ', Address) as details
                FROM Customer
                WHERE FullName LIKE %s OR Phone LIKE %s
                LIMIT 5
            """, (f"%{q}%", f"%{q}%"))
            results.extend([{**row, 'type': 'customer'} for row in cur.fetchall()])
            
            # Search suppliers
            cur.execute("""
                SELECT 'supplier' as type, SupplierID as id, SupplierName as name,
                       CONCAT('Nhà cung cấp: ', SupplierName) as display_name,
                       'Nhà cung cấp' as details
                FROM Supplier
                WHERE SupplierName LIKE %s
                LIMIT 5
            """, (f"%{q}%",))
            results.extend([{**row, 'type': 'supplier'} for row in cur.fetchall()])
            
            # Search employees
            cur.execute("""
                SELECT 'employee' as type, e.EmployeeID as id, e.FullName as name,
                       CONCAT('Nhân viên: ', e.FullName) as display_name,
                       CONCAT('Chức vụ: ', COALESCE(p.PositionName, 'Chưa xác định')) as details
                FROM Employee e
                LEFT JOIN `Position` p ON p.PositionID = e.PositionID
                WHERE e.FullName LIKE %s
                LIMIT 5
            """, (f"%{q}%",))
            results.extend([{**row, 'type': 'employee'} for row in cur.fetchall()])
            
            return {"results": results}

@router.get("/ui/api/categories")
async def get_categories():
    """Get all categories"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT CategoryID, CategoryName FROM Category ORDER BY CategoryName")
            return {"categories": cur.fetchall()}

@router.get("/ui/api/counters")
async def get_counters():
    """Get all counters"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT c.CounterID, c.CounterName, cat.CategoryName 
                FROM Counter c
                LEFT JOIN Category cat ON cat.CategoryID = c.CategoryID
                ORDER BY c.CounterName
            """)
            return {"counters": cur.fetchall()}

@router.get("/ui/api/products/by-category/{category_id}")
async def get_products_by_category(category_id: int):
    """Get products by category sorted by display quantity"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_list_by_category_sorted_by_display_qty", [category_id])
            return {"products": cur.fetchall()}

@router.get("/ui/api/products/by-counter/{counter_id}")
async def get_products_by_counter(counter_id: int):
    """Get products by counter sorted by display quantity"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_list_by_counter_sorted_by_display_qty", [counter_id])
            return {"products": cur.fetchall()}

@router.get("/ui/api/products/all-by-total")
async def get_all_products_by_total():
    """Get all products sorted by total quantity"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_list_all_by_total_qty")
            return {"products": cur.fetchall()}

@router.post("/ui/api/update-near-expiry-prices")
async def update_near_expiry_prices():
    """Update prices for near expiry products"""
    with get_db() as conn:
        with conn.cursor() as cur:
            try:
                cur.callproc("sp_update_near_expiry_prices")
                conn.commit()
                return {"status": "success", "message": "Cập nhật giá thành công"}
            except Exception as e:
                conn.rollback()
                raise HTTPException(status_code=400, detail=str(e))
