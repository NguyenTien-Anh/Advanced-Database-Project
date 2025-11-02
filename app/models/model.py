from pydantic import BaseModel
from typing import Optional, List

class ProductRefill(BaseModel):
    product_id: int
    counter_id: int
    warehouse_id: int
    quantity: int

class OrderCreate(BaseModel):
    order_date: str
    customer_id: Optional[int]
    employee_id: int

class OrderDetailAdd(BaseModel):
    product_id: int
    quantity: int