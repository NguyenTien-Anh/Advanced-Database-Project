from fastapi import APIRouter
from app.core.database import get_db
from pydantic import BaseModel

router = APIRouter(prefix="/suppliers", tags=["Suppliers"])

class SupplierCreate(BaseModel):
    name: str

@router.get("/")
def list_suppliers():
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM Supplier")
            return cur.fetchall()

@router.post("/create")
def create_supplier(req: SupplierCreate):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO Supplier (SupplierName) VALUES (%s)", (req.name,))
        conn.commit()
        return {"status": "created"}

@router.put("/{supplier_id}")
def update_supplier(supplier_id: int, req: SupplierCreate):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE Supplier SET SupplierName=%s WHERE SupplierID=%s",
                        (req.name, supplier_id))
        conn.commit()
        return {"status": "updated"}

@router.delete("/{supplier_id}")
def delete_supplier(supplier_id: int):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM Supplier WHERE SupplierID=%s", (supplier_id,))
        conn.commit()
        return {"status": "deleted"}