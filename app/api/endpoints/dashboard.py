"""
Reports API endpoints
"""

from fastapi import APIRouter, HTTPException, Query
from typing import List
from datetime import date
from app.services.report_service import ReportService

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/products/sales-ranking")
async def get_product_sales_ranking(
    month: int = Query(..., ge=1, le=12),
    year: int = Query(..., ge=2020)
):
    """Xếp hạng sản phẩm theo doanh thu tháng"""
    service = ReportService()
    ranking = await service.get_product_sales_ranking(month, year)
    return ranking


@router.get("/customers/ranking")
async def get_customer_ranking():
    """Xếp hạng khách hàng theo chi tiêu"""
    service = ReportService()
    ranking = await service.get_customer_ranking()
    return ranking


@router.get("/suppliers/ranking")
async def get_supplier_ranking():
    """Xếp hạng nhà cung cấp theo doanh thu"""
    service = ReportService()
    ranking = await service.get_supplier_ranking()
    return ranking


@router.get("/employees/sales-ranking")
async def get_employee_sales_ranking(
    month: int = Query(..., ge=1, le=12),
    year: int = Query(..., ge=2020)
):
    """Xếp hạng nhân viên theo doanh số tháng"""
    service = ReportService()
    ranking = await service.get_employee_sales_ranking(month, year)
    return ranking


@router.get("/inventory/low-stock-alerts")
async def get_low_stock_alerts():
    """Cảnh báo hàng sắp hết"""
    service = ReportService()
    alerts = await service.get_low_stock_alerts()
    return alerts


@router.get("/products/expiring")
async def get_expiring_products():
    """Sản phẩm sắp hết hạn"""
    service = ReportService()
    products = await service.get_expiring_products()
    return products


@router.get("/inventory/out-of-stock-warehouse")
async def get_out_of_stock_in_warehouse():
    """Sản phẩm hết hàng trong kho nhưng còn trên quầy"""
    service = ReportService()
    products = await service.get_out_of_stock_in_warehouse()
    return products


@router.get("/sales/daily-summary")
async def get_daily_sales_summary(target_date: date = Query(...)):
    """Tóm tắt doanh số ngày"""
    service = ReportService()
    summary = await service.get_daily_sales_summary(target_date)
    return summary


@router.get("/sales/monthly-summary")
async def get_monthly_sales_summary(
    month: int = Query(..., ge=1, le=12),
    year: int = Query(..., ge=2020)
):
    """Tóm tắt doanh số tháng"""
    service = ReportService()
    summary = await service.get_monthly_sales_summary(month, year)
    return summary


@router.get("/categories/sales")
async def get_category_sales(
    month: int = Query(..., ge=1, le=12),
    year: int = Query(..., ge=2020)
):
    """Doanh số theo danh mục"""
    service = ReportService()
    sales = await service.get_category_sales(month, year)
    return sales


@router.get("/customers/statistics")
async def get_customer_statistics():
    """Thống kê khách hàng"""
    service = ReportService()
    stats = await service.get_customer_statistics()
    return stats


@router.get("/suppliers/statistics")
async def get_supplier_statistics():
    """Thống kê nhà cung cấp"""
    service = ReportService()
    stats = await service.get_supplier_statistics()
    return stats


@router.get("/employees/statistics")
async def get_employee_statistics():
    """Thống kê nhân viên"""
    service = ReportService()
    stats = await service.get_employee_statistics()
    return stats


@router.get("/inventory/statistics")
async def get_inventory_statistics():
    """Thống kê tồn kho"""
    service = ReportService()
    stats = await service.get_inventory_statistics()
    return stats


@router.get("/products/statistics")
async def get_product_statistics():
    """Thống kê sản phẩm"""
    service = ReportService()
    stats = await service.get_product_statistics()
    return stats


@router.get("/products/by-category")
async def get_products_by_category():
    """Sản phẩm theo danh mục"""
    service = ReportService()
    products = await service.get_products_by_category()
    return products


@router.get("/products/by-counter")
async def get_products_by_counter():
    """Sản phẩm theo quầy"""
    service = ReportService()
    products = await service.get_products_by_counter()
    return products


@router.get("/products/low-stock-on-display")
async def get_low_stock_on_display():
    """Sản phẩm sắp hết trên quầy"""
    service = ReportService()
    products = await service.get_low_stock_on_display()
    return products


@router.get("/products/expired")
async def get_expired_products():
    """Sản phẩm đã hết hạn"""
    service = ReportService()
    products = await service.get_expired_products()
    return products


@router.get("/inventory/overview")
async def get_inventory_overview(
    sort_by: str = Query("product_name", description="Sort by: product_name, category, warehouse_qty, display_qty, total_qty"),
    category_id: int = Query(None, description="Filter by category ID")
):
    """Tổng quan tồn kho"""
    service = ReportService()
    overview = await service.get_inventory_overview(sort_by, category_id)
    return overview


@router.get("/inventory/low-stock-on-display")
async def get_low_stock_on_display():
    """Sản phẩm sắp hết trên quầy"""
    service = ReportService()
    products = await service.get_low_stock_on_display()
    return products


@router.get("/debug/orders-count")
async def get_orders_count():
    """Debug: Kiểm tra số lượng đơn hàng"""
    from app.core.database import DatabaseOperations
    
    # Đếm tổng số đơn hàng
    total_orders_query = "SELECT COUNT(*) as total FROM `Order`"
    total_orders = await DatabaseOperations.execute_scalar(total_orders_query)
    
    # Đếm đơn hàng trong tháng này
    current_month_query = """
        SELECT COUNT(*) as current_month 
        FROM `Order` 
        WHERE MONTH(OrderDate) = MONTH(CURDATE()) 
        AND YEAR(OrderDate) = YEAR(CURDATE())
    """
    current_month_orders = await DatabaseOperations.execute_scalar(current_month_query)
    
    # Lấy 5 đơn hàng gần nhất
    recent_orders_query = """
        SELECT OrderID, OrderDate, CustomerID, EmployeeID, TotalAmount
        FROM `Order` 
        ORDER BY OrderDate DESC 
        LIMIT 5
    """
    recent_orders = await DatabaseOperations.execute_query(recent_orders_query)
    
    return {
        "total_orders": total_orders,
        "current_month_orders": current_month_orders,
        "recent_orders": recent_orders
    }


@router.get("/available-years")
async def get_available_years():
    """Lấy danh sách năm có dữ liệu đơn hàng"""
    from app.core.database import DatabaseOperations
    
    query = """
        SELECT DISTINCT YEAR(OrderDate) as year
        FROM `Order`
        ORDER BY year DESC
    """
    results = await DatabaseOperations.execute_query(query)
    years = [row['year'] for row in results] if results else []
    
    # Always include common years for flexibility
    common_years = [2025, 2024, 2023, 2022, 2021, 2020]
    for year in common_years:
        if year not in years:
            years.append(year)
    
    # Sort in descending order
    years.sort(reverse=True)
    
    return {"years": years}
