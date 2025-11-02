from fastapi import APIRouter, HTTPException, Query
from app.core.database import get_db
from app.models.model import OrderCreate, OrderDetailAdd

router = APIRouter(prefix="/orders", tags=["Orders"])

@router.get("/")
def list_orders(q: str = Query(""), page: int = Query(1)):
    """
    Lấy danh sách đơn hàng với tìm kiếm và phân trang
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            # Tìm kiếm đơn hàng
            search_condition = ""
            params = []
            if q:
                search_condition = """
                    AND (o.OrderID LIKE %s 
                         OR c.FullName LIKE %s 
                         OR e.FullName LIKE %s)
                """
                search_term = f"%{q}%"
                params = [search_term, search_term, search_term]
            
            cur.execute(f"""
                SELECT o.OrderID, o.OrderDate, 
                       c.FullName as CustomerName,
                       e.FullName as EmployeeName,
                       COALESCE(SUM(od.QuantitySold * od.UnitPrice), 0) as TotalAmount,
                       'pending' as Status
                FROM `Order` o
                LEFT JOIN Customer c ON c.CustomerID = o.CustomerID
                LEFT JOIN Employee e ON e.EmployeeID = o.EmployeeID
                LEFT JOIN OrderDetail od ON od.OrderID = o.OrderID
                WHERE 1=1 {search_condition}
                GROUP BY o.OrderID, o.OrderDate, c.FullName, e.FullName
                ORDER BY o.OrderDate DESC
                LIMIT 20 OFFSET %s
            """, params + [(page - 1) * 20])
            return cur.fetchall()

@router.get("/stats")
def get_order_stats():
    """
    Lấy thống kê đơn hàng
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT 
                    COUNT(*) as total_orders,
                    COUNT(CASE WHEN DATE(OrderDate) = CURDATE() THEN 1 END) as today_orders,
                    COUNT(CASE WHEN Status = 'completed' THEN 1 END) as completed_orders,
                    COUNT(CASE WHEN Status = 'pending' THEN 1 END) as pending_orders,
                    COUNT(CASE WHEN Status = 'cancelled' THEN 1 END) as cancelled_orders
                FROM `Order`
            """)
            return cur.fetchone()

@router.get("/{order_id}/details")
def get_order_details(order_id: int):
    """
    Lấy chi tiết đơn hàng
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT od.ProductID, p.ProductName, od.QuantitySold, od.UnitPrice
                FROM OrderDetail od
                JOIN Product p ON p.ProductID = od.ProductID
                WHERE od.OrderID = %s
            """, (order_id,))
            return cur.fetchall()

@router.post("/")
def create_order(req: OrderCreate):
    with get_db() as conn:
        with conn.cursor() as cur:
            try:
                cur.callproc("sp_create_order",
                             [req.order_date, req.customer_id, req.employee_id, 0])
                cur.execute("SELECT LAST_INSERT_ID() AS id")
                order_id = cur.fetchone()["id"]
                conn.commit()
                return {"order_id": order_id}
            except Exception as e:
                conn.rollback()
                raise HTTPException(status_code=400, detail=str(e))

@router.post("/{order_id}/add-item")
def add_order_item(order_id: int, req: OrderDetailAdd):
    with get_db() as conn:
        try:
            with conn.cursor() as cur:
                cur.callproc("sp_add_order_detail",
                             [order_id, req.product_id, req.quantity])
            conn.commit()
            return {"status": "ok"}
        except Exception as e:
            conn.rollback()
            raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{order_id}/items/{product_id}")
def remove_order_item(order_id: int, product_id: int):
    """
    Xóa sản phẩm khỏi đơn hàng
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM OrderDetail WHERE OrderID = %s AND ProductID = %s", 
                       (order_id, product_id))
            conn.commit()
            return {"status": "deleted"}

@router.post("/{order_id}/complete")
def complete_order(order_id: int):
    """
    Hoàn thành đơn hàng và cập nhật tồn kho
    """
    with get_db() as conn:
        try:
            with conn.cursor() as cur:
                # Cập nhật trạng thái đơn hàng
                cur.execute("UPDATE `Order` SET Status = 'completed' WHERE OrderID = %s", (order_id,))
                
                # Trừ tồn kho trên quầy (logic này cần được implement trong stored procedure)
                cur.execute("""
                    UPDATE Display d
                    JOIN OrderDetail od ON od.ProductID = d.ProductID
                    SET d.CurrentDisplayQty = d.CurrentDisplayQty - od.QuantitySold
                    WHERE od.OrderID = %s
                """, (order_id,))
                
            conn.commit()
            return {"status": "completed"}
        except Exception as e:
            conn.rollback()
            raise HTTPException(status_code=400, detail=str(e))