from fastapi import APIRouter
from app.core.database import get_db
from pydantic import BaseModel

router = APIRouter(prefix="/customers", tags=["Customers"])

class CustomerCreate(BaseModel):
    fullname: str
    phone: str
    address: str

@router.get("/")
def list_customers():
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM Customer")
            return cur.fetchall()

@router.post("/create")
def create_customer(req: CustomerCreate):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO Customer (FullName, Phone, Address)
                VALUES (%s, %s, %s)
            """, (req.fullname, req.phone, req.address))
        conn.commit()
        return {"status": "created"}

@router.put("/{customer_id}")
def update_customer(customer_id: int, req: CustomerCreate):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE Customer
                   SET FullName=%s, Phone=%s, Address=%s
                 WHERE CustomerID=%s
            """, (req.fullname, req.phone, req.address, customer_id))
        conn.commit()
        return {"status": "updated"}

@router.delete("/{customer_id}")
def delete_customer(customer_id: int):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM Customer WHERE CustomerID=%s", (customer_id,))
        conn.commit()
        return {"status": "deleted"}