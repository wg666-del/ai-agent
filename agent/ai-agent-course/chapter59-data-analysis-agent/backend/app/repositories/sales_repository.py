from app.models.user import CurrentUser
from app.security.permissions import filter_authorized_rows


SALES_DATA = [
    {
        "branch": "east",
        "department": "sales",
        "employee_id": "employee_001",
        "month": "2026-01",
        "sales": 120000,
        "orders": 120,
    },
    {
        "branch": "east",
        "department": "sales",
        "employee_id": "employee_001",
        "month": "2026-02",
        "sales": 110000,
        "orders": 112,
    },
    {
        "branch": "east",
        "department": "sales",
        "employee_id": "employee_001",
        "month": "2026-03",
        "sales": 90000,
        "orders": 96,
    },
    {
        "branch": "east",
        "department": "sales",
        "employee_id": "employee_002",
        "month": "2026-01",
        "sales": 80000,
        "orders": 80,
    },
    {
        "branch": "east",
        "department": "sales",
        "employee_id": "employee_002",
        "month": "2026-02",
        "sales": 85000,
        "orders": 84,
    },
    {
        "branch": "east",
        "department": "sales",
        "employee_id": "employee_002",
        "month": "2026-03",
        "sales": 88000,
        "orders": 87,
    },
    {
        "branch": "south",
        "department": "sales",
        "employee_id": "employee_003",
        "month": "2026-01",
        "sales": 160000,
        "orders": 160,
    },
    {
        "branch": "south",
        "department": "sales",
        "employee_id": "employee_003",
        "month": "2026-02",
        "sales": 170000,
        "orders": 172,
    },
    {
        "branch": "south",
        "department": "sales",
        "employee_id": "employee_003",
        "month": "2026-03",
        "sales": 180000,
        "orders": 180,
    },
]


class SalesRepository:
    def get_authorized_sales(
        self,
        user: CurrentUser,
    ) -> list[dict]:
        return filter_authorized_rows(
            user,
            SALES_DATA,
        )