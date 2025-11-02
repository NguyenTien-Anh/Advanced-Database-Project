"""
Statistics and Reports API endpoints
"""

from fastapi import APIRouter, Request, HTTPException, Query
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from app.core.database import get_db
from typing import Optional
from typing import List, Dict, Any
import json

router = APIRouter(prefix="/stats", tags=["Statistics"])

# Setup templates
templates = Jinja2Templates(directory="app/templates")

@router.get("/", response_class=HTMLResponse)
async def stats_page(request: Request):
    """Statistics dashboard page"""
    return templates.TemplateResponse("stats.html", {"request": request})

@router.get("/overview")
async def get_overview():
    """Get system overview statistics"""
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

@router.get("/inventory/overview")
async def get_inventory_overview():
    """Get inventory overview"""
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
async def get_low_stock_on_display():
    """Get products low on display but has warehouse stock"""
    with get_db() as conn:
        with conn.cursor() as cur:
            # Sử dụng stored procedure
            cur.callproc("sp_list_low_on_display_but_has_warehouse")
            return cur.fetchall()

@router.get("/inventory/out-of-warehouse")
async def get_out_of_warehouse():
    """Get products out of warehouse but still on display"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_list_out_of_warehouse_but_on_display")
            return cur.fetchall()

@router.get("/products/sales-ranking")
async def get_products_sales_ranking(
    year: int = Query(2024),
    month: int = Query(1)
):
    """Get products sales ranking by revenue"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_products_by_revenue_desc", [year, month])
            return cur.fetchall()

@router.get("/customers/ranking")
async def get_customers_ranking():
    """Get customers ranking by total spending"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_rank_customers_alltime")
            return cur.fetchall()

@router.get("/employees/{year}/{month}")
async def get_employees_ranking(year: int, month: int):
    """Get employees ranking by sales"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_rank_employees_by_sales", [year, month])
            return cur.fetchall()

@router.get("/suppliers/{year}/{month}")
async def get_suppliers_ranking(year: int, month: int):
    """Get suppliers ranking by revenue"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_rank_suppliers_by_revenue", [year, month])
            return cur.fetchall()

@router.get("/inventory/expiring")
async def get_expiring_products(days: int = Query(7)):
    """Get products expiring soon"""
    from datetime import date
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_find_expired_products", [-days, date.today()])
            return cur.fetchall()

@router.get("/inventory/expired")
async def get_expired_products():
    """Get expired products"""
    from datetime import date
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_find_expired_products", [0, date.today()])
            return cur.fetchall()

@router.get("/products/by-category/{category_id}")
async def get_products_by_category(category_id: int):
    """Get products by category sorted by display quantity"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_list_by_category_sorted_by_display_qty", [category_id])
            return cur.fetchall()

@router.get("/products/by-counter/{counter_id}")
async def get_products_by_counter(counter_id: int):
    """Get products by counter sorted by display quantity"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_list_by_counter_sorted_by_display_qty", [counter_id])
            return cur.fetchall()

@router.get("/inventory/all-by-total-qty")
async def get_all_products_by_total_qty():
    """Get all products sorted by total quantity"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_list_all_by_total_qty")
            return cur.fetchall()

@router.get("/restock-alerts")
async def get_restock_alerts():
    """Get restock alerts"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_restock_alerts")
            return cur.fetchall()

@router.get("/display-status")
async def get_display_status() -> List[Dict[str, Any]]:
    """Get display status and group warehouse details into a nested array."""
    
    # 1. Lấy dữ liệu thô từ DB (Dạng phẳng, có lặp lại)
    raw_data = []
    with get_db() as conn:
        with conn.cursor() as cur:
            # cur.callproc("sp_display_status") # Thay bằng procedure mới
            cur.callproc("sp_display_status")
            raw_data = cur.fetchall()

    # Nếu không có dữ liệu, trả về mảng rỗng
    if not raw_data:
        return []

    # 2. Định nghĩa các cột để dễ dàng truy cập (Tên cột từ DB)
    # LƯU Ý: Nếu fetchall() trả về dict, bước này sẽ dễ hơn
    # Giả định fetchall() trả về tuple theo thứ tự các cột trong procedure
    
    # Thứ tự cột: (CounterID, CounterName, ProductID, ProductName, CurrentDisplayQty, 
    #              RefillThreshold, TotalWarehouseQty, WarehouseName, WarehouseQty, Status)
    
    
    # 3. Logic Gom nhóm (Grouping)
    grouped_results = {}
    
    for row in raw_data:
        # Giả định row là một dictionary nếu database connector hỗ trợ
        # Nếu row là tuple, bạn cần gán thủ công:
        key = row['ProductID']
        
        # Tạo key chính cho sản phẩm/quầy nếu chưa có
        if key not in grouped_results:
            grouped_results[key] = {
                "CounterID": row['CounterID'],
                "CounterName": row['CounterName'],
                "ProductID": row['ProductID'],
                "ProductName": row['ProductName'],
                "CurrentDisplayQty": row['CurrentDisplayQty'],
                "RefillThreshold": row['RefillThreshold'],
                "WarehouseQty": row['TotalWarehouseQty'], # Tổng tồn kho
                "Status": row['Status'],
                "WarehouseDetails": []
            }
        
        # Thêm chi tiết kho vào mảng WarehouseDetails
        grouped_results[key]["WarehouseDetails"].append({
            "Id": row['WarehouseID'],
            "Name": row['WarehouseName'],
            "Quantity": row['WarehouseQty']
        })

    # 4. Trả về kết quả dưới dạng danh sách các dictionary
    return list(grouped_results.values())

@router.post("/update-near-expiry-prices")
async def update_near_expiry_prices():
    """Update prices for near expiry products"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.callproc("sp_update_near_expiry_prices")
        conn.commit()
        return {"status": "prices updated"}

@router.get("/monthly-summary")
async def get_monthly_summary(
    year: int = Query(2024),
    month: int = Query(1)
):
    """Get monthly summary"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT 
                    COUNT(DISTINCT o.OrderID) as total_orders,
                    COALESCE(SUM(od.QuantitySold * od.UnitPrice), 0) as total_revenue,
                    COUNT(DISTINCT o.CustomerID) as unique_customers
                FROM `Order` o
                LEFT JOIN OrderDetail od ON od.OrderID = o.OrderID
                WHERE YEAR(o.OrderDate) = %s AND MONTH(o.OrderDate) = %s
            """, (year, month))
            return cur.fetchone()

@router.get("/daily-summary")
async def get_daily_summary(target_date: str = Query(...)):
    """Get daily summary"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT 
                    COUNT(DISTINCT o.OrderID) as total_orders,
                    COALESCE(SUM(od.QuantitySold * od.UnitPrice), 0) as total_revenue,
                    COUNT(DISTINCT o.CustomerID) as unique_customers
                FROM `Order` o
                LEFT JOIN OrderDetail od ON od.OrderID = o.OrderID
                WHERE DATE(o.OrderDate) = %s
            """, (target_date,))
            return cur.fetchone()

