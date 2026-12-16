from typing import Literal

from pydantic import BaseModel


Role = Literal[
"hq_manager",
"branch_manager",
"department_manager",
"employee",
]


class CurrentUser(BaseModel):
    user_id: str
    role: Role
    branch: str | None = None
    department: str | None = None
    employee_id: str | None = None