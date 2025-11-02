from fastapi import APIRouter, HTTPException, Query
from app.core.database import get_db
from app.models.model import ProductRefill

router = APIRouter(prefix="/products", tags=["Products"])

@router.get("/")
def list_products(q: str = Query(""), sort_by: str = Query("name")):
    """
    Lấy danh sách sản phẩm với tìm kiếm và sắp xếp
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            # Điều kiện tìm kiếm
            search_condition = ""
            params = []
            if q:
                search_condition = "AND p.ProductName LIKE %s"
                params.append(f"%{q}%")
            
            # Điều kiện sắp xếp
            order_by = "p.ProductName"
            if sort_by == "price":
                order_by = "p.SellingPrice"
            elif sort_by == "stock":
                order_by = "Total DESC"
            elif sort_by == "category":
                order_by = "c.CategoryName, p.ProductName"
            
            cur.execute(f"""
                SELECT p.ProductID, p.ProductName, p.PurchasePrice, p.SellingPrice,
                       s.SupplierName, c.CategoryName,
                       fn_total_display_qty(p.ProductID) AS OnDisplay,
                       fn_total_warehouse_qty(p.ProductID, NULL) AS InWarehouse,
                       fn_total_stock(p.ProductID) AS Total
                FROM Product p
                LEFT JOIN Supplier s ON s.SupplierID = p.SupplierID
                LEFT JOIN Category c ON c.CategoryID = p.CategoryID
                WHERE 1=1 {search_condition}
                ORDER BY {order_by}
            """, params)
            return cur.fetchall()

@router.get("/stats")
def get_product_stats():
    """
    Lấy thống kê sản phẩm
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT 
                    COUNT(DISTINCT p.ProductID) as total_products,
                    COUNT(DISTINCT CASE WHEN p.IsActive = 1 THEN p.ProductID END) as active_products,
                    COUNT(DISTINCT CASE WHEN fn_total_display_qty(p.ProductID) < 10 THEN p.ProductID END) as low_stock_products,
                    COUNT(DISTINCT CASE WHEN p.ExpiryDate <= DATE_ADD(CURDATE(), INTERVAL 7 DAY) THEN p.ProductID END) as expiring_products
                FROM Product p
            """)
            return cur.fetchone()

@router.post("/refill")
def refill_display(req: ProductRefill):
    with get_db() as conn:
        try:
            with conn.cursor() as cur:
                cur.callproc("sp_refill_display",
                             [req.product_id, req.counter_id,
                              req.warehouse_id, req.quantity])
            conn.commit()
            return {"status": "ok"}
        except Exception as e:
            conn.rollback()
            raise HTTPException(status_code=400, detail=str(e))

@router.post("/update-near-expiry")
def update_near_expiry():
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_update_near_expiry_prices")
        conn.commit()
        return {"status": "prices updated"}

from pydantic import BaseModel

class ProductCreate(BaseModel):
    name: str
    purchase_price: float
    selling_price: float
    supplier_id: int
    category_id: int
    shelf_life: int

@router.post("/create")
def create_product(req: ProductCreate):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO Product(ProductName, PurchasePrice, SellingPrice, SupplierID, CategoryID, ShelfLifeDays)
                VALUES(%s, %s, %s, %s, %s, %s)
            """, (req.name, req.purchase_price, req.selling_price,
                  req.supplier_id, req.category_id, req.shelf_life))
        conn.commit()
        return {"status": "created"}

@router.put("/{product_id}")
def update_product(product_id: int, req: ProductCreate):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE Product
                   SET ProductName=%s, PurchasePrice=%s, SellingPrice=%s,
                       SupplierID=%s, CategoryID=%s, ShelfLifeDays=%s
                 WHERE ProductID=%s
            """, (req.name, req.purchase_price, req.selling_price,
                  req.supplier_id, req.category_id, req.shelf_life, product_id))
        conn.commit()
        return {"status": "updated"}

@router.delete("/{product_id}")
def delete_product(product_id: int):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM Product WHERE ProductID=%s", (product_id,))
        conn.commit()
        return {"status": "deleted"}