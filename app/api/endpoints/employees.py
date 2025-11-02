from fastapi import APIRouter
from app.core.database import get_db
from pydantic import BaseModel

router = APIRouter(prefix="/employees", tags=["Employees"])

@router.get("/")
def list_employees():
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT e.EmployeeID, p.PositionName, p.BaseSalary, p.HourlyRate
                FROM Employee e
                JOIN Position p ON p.PositionID = e.PositionID
            """)
            return cur.fetchall()

@router.get("/salary/{year}/{month}")
def salary_by_month(year: int, month: int):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT e.EmployeeID, p.PositionName,
                       es.HoursWorked,
                       (p.BaseSalary + p.HourlyRate * es.HoursWorked) AS TotalSalary
                FROM EmployeeSalary es
                JOIN Employee e ON e.EmployeeID = es.EmployeeID
                JOIN Position p ON p.PositionID = e.PositionID
                WHERE es.SalaryYear=%s AND es.SalaryMonth=%s
            """, (year, month))
            return cur.fetchall()

class EmployeeCreate(BaseModel):
    position_id: int

@router.post("/create")
def create_employee(req: EmployeeCreate):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO Employee (PositionID) VALUES (%s)", (req.position_id,))
        conn.commit()
        return {"status": "created"}

@router.put("/{employee_id}")
def update_employee(employee_id: int, req: EmployeeCreate):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE Employee SET PositionID=%s WHERE EmployeeID=%s",
                        (req.position_id, employee_id))
        conn.commit()
        return {"status": "updated"}

@router.delete("/{employee_id}")
def delete_employee(employee_id: int):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM Employee WHERE EmployeeID=%s", (employee_id,))
        conn.commit()
        return {"status": "deleted"}