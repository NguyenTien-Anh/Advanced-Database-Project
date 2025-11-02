from fastapi import APIRouter, Query
from app.core.database import get_db

router = APIRouter(prefix="/reports", tags=["Reports"])

@router.get("/overview")
def get_overview():
    """
    Lấy tổng quan hệ thống
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT 
                    (SELECT COUNT(*) FROM Product) as total_products,
                    (SELECT COUNT(*) FROM Customer) as total_customers,
                    (SELECT COUNT(*) FROM `Order`) as total_orders,
                    (SELECT COALESCE(SUM(od.QuantitySold * od.UnitPrice), 0) 
                     FROM OrderDetail od) as total_revenue
            """)
            return cur.fetchone()

@router.get("/monthly-summary")
def get_monthly_summary(year: int = Query(None), month: int = Query(None)):
    """
    Lấy báo cáo tháng
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            if year and month:
                cur.execute("""
                    SELECT 
                        COUNT(DISTINCT o.OrderID) as total_orders,
                        COALESCE(SUM(od.QuantitySold * od.UnitPrice), 0) as total_revenue,
                        COUNT(DISTINCT o.CustomerID) as unique_customers
                    FROM `Order` o
                    LEFT JOIN OrderDetail od ON od.OrderID = o.OrderID
                    WHERE YEAR(o.OrderDate) = %s AND MONTH(o.OrderDate) = %s
                """, (year, month))
            else:
                cur.execute("""
                    SELECT 
                        COUNT(DISTINCT o.OrderID) as total_orders,
                        COALESCE(SUM(od.QuantitySold * od.UnitPrice), 0) as total_revenue,
                        COUNT(DISTINCT o.CustomerID) as unique_customers
                    FROM `Order` o
                    LEFT JOIN OrderDetail od ON od.OrderID = o.OrderID
                    WHERE YEAR(o.OrderDate) = YEAR(CURDATE()) AND MONTH(o.OrderDate) = MONTH(CURDATE())
                """)
            return cur.fetchone()

@router.get("/products/sales-ranking")
def get_products_sales_ranking(year: int = Query(None), month: int = Query(None)):
    """
    Lấy xếp hạng sản phẩm theo doanh thu
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            if year and month:
                cur.callproc("sp_products_by_revenue_desc", [year, month])
            else:
                cur.callproc("sp_products_by_revenue_desc", [None, None])
            return cur.fetchall()

@router.get("/inventory/overview")
def get_inventory_overview():
    """
    Lấy tổng quan tồn kho
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT p.ProductID, p.ProductName, c.CategoryName,
                       fn_total_warehouse_qty(p.ProductID, NULL) as InWarehouse,
                       fn_total_display_qty(p.ProductID) as OnDisplay,
                       fn_total_stock(p.ProductID) as Total
                FROM Product p
                LEFT JOIN Category c ON c.CategoryID = p.CategoryID
                ORDER BY p.ProductName
            """)
            return cur.fetchall()

@router.get("/inventory/low-stock-on-display")
def get_low_stock_on_display():
    """
    Lấy sản phẩm ít trên quầy nhưng còn trong kho
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_list_low_on_display_but_has_warehouse")
            return cur.fetchall()

@router.get("/inventory/out-of-warehouse")
def get_out_of_warehouse():
    """
    Lấy sản phẩm hết kho nhưng còn trên quầy
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_list_out_of_warehouse_but_on_display")
            return cur.fetchall()

@router.get("/inventory/expiring")
def get_expiring_products(days: int = Query(7)):
    """
    Lấy sản phẩm sắp hết hạn
    """
    from datetime import date
    print(days)
    print(date.today())
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_find_expired_products", [days, date.today()])
            return cur.fetchall()

@router.get("/inventory/expired")
def get_expired_products():
    """
    Lấy sản phẩm đã hết hạn
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_find_expired_products", [0, None])
            return cur.fetchall()

@router.get("/customers/ranking")
def get_customers_ranking():
    """
    Lấy xếp hạng khách hàng
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_rank_customers_alltime")
            return cur.fetchall()

@router.get("/employees/{year}/{month}")
def get_employees_ranking(year: int, month: int):
    """
    Lấy xếp hạng nhân viên theo doanh số
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_rank_employees_by_sales", [year, month])
            return cur.fetchall()

@router.get("/suppliers/{year}/{month}")
def get_suppliers_ranking(year: int, month: int):
    """
    Lấy xếp hạng nhà cung cấp theo doanh thu
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_rank_suppliers_by_revenue", [year, month])
            return cur.fetchall()

@router.get("/low-stock")
def low_stock_alerts():
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_restock_alerts")
            return cur.fetchall()

@router.get("/out-of-warehouse")
def out_of_warehouse():
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_list_out_of_warehouse_but_on_display")
            return cur.fetchall()

@router.get("/revenue/{year}/{month}")
def revenue_by_month(year: int, month: int):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_products_by_revenue_desc", [year, month])
            return cur.fetchall()

@router.get("/customers/rank")
def rank_customers():
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_rank_customers_alltime")
            return cur.fetchall()

@router.get("/employees/{year}/{month}")
def rank_employees(year: int, month: int):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_rank_employees_by_sales", [year, month])
            return cur.fetchall()

@router.get("/suppliers/{year}/{month}")
def rank_suppliers(year: int, month: int):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_rank_suppliers_by_revenue", [year, month])
            return cur.fetchall()

# NEW: Hàng quá hạn
@router.get("/expired")
def expired_products(threshold: int = 7):
    from datetime import date
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_find_expired_products", [threshold, date.today()])
            return cur.fetchall()

# NEW: Hàng sắp hết hạn
@router.get("/expiring")
def expiring_products(days_ahead: int = 7):
    from datetime import date
    print(days_ahead)
    print(date.today())
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_find_expired_products", [days_ahead, date.today()])
            return cur.fetchall()

# NEW: Liệt kê sản phẩm theo Category (tăng dần số lượng quầy)
@router.get("/category/{cat_id}")
def products_by_category(cat_id: int):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_list_by_category_sorted_by_display_qty", [cat_id])
            return cur.fetchall()

# NEW: Liệt kê sản phẩm theo Counter (tăng dần số lượng quầy)
@router.get("/counter/{counter_id}")
def products_by_counter(counter_id: int):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_list_by_counter_sorted_by_display_qty", [counter_id])
            return cur.fetchall()

@router.get("/revenue-ranking")
def get_revenue_ranking(year: int = Query(None), month: int = Query(None)):
    """
    Lấy xếp hạng doanh thu theo sản phẩm
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            if year and month:
                cur.execute("""
                    SELECT 
                        p.ProductID,
                        p.ProductName,
                        COALESCE(SUM(od.QuantitySold * od.UnitPrice), 0) as Revenue,
                        COALESCE(SUM(od.QuantitySold), 0) as QuantitySold
                    FROM Product p
                    LEFT JOIN OrderDetail od ON p.ProductID = od.ProductID
                    LEFT JOIN `Order` o ON od.OrderID = o.OrderID
                    WHERE YEAR(o.OrderDate) = %s AND MONTH(o.OrderDate) = %s
                    GROUP BY p.ProductID, p.ProductName
                    HAVING Revenue > 0
                    ORDER BY Revenue DESC
                """, (year, month))
            else:
                # Lấy dữ liệu tháng hiện tại
                cur.execute("""
                    SELECT 
                        p.ProductID,
                        p.ProductName,
                        COALESCE(SUM(od.QuantitySold * od.UnitPrice), 0) as Revenue,
                        COALESCE(SUM(od.QuantitySold), 0) as QuantitySold
                    FROM Product p
                    LEFT JOIN OrderDetail od ON p.ProductID = od.ProductID
                    LEFT JOIN `Order` o ON od.OrderID = o.OrderID
                    WHERE YEAR(o.OrderDate) = YEAR(CURDATE()) 
                    AND MONTH(o.OrderDate) = MONTH(CURDATE())
                    GROUP BY p.ProductID, p.ProductName
                    HAVING Revenue > 0
                    ORDER BY Revenue DESC
                """)
            return cur.fetchall()