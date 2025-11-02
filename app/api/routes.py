"""
API routes configuration
"""

from fastapi import APIRouter
from app.api.endpoints import (
    products, orders, reports, inventory, display,
    employees, positions, counters, categories,
    customers, suppliers, stats
)

# Create main API router
api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(products.router)
api_router.include_router(orders.router)
api_router.include_router(reports.router)
api_router.include_router(inventory.router)
api_router.include_router(display.router)
api_router.include_router(employees.router)
api_router.include_router(positions.router)
api_router.include_router(counters.router)
api_router.include_router(categories.router)
api_router.include_router(customers.router)
api_router.include_router(suppliers.router)
api_router.include_router(stats.router)