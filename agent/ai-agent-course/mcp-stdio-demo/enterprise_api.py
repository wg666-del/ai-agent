from fastapi import FastAPI, HTTPException

app = FastAPI(title="Enterprise Business API")

EMPLOYEES = {
    "E1001": {
        "employee_id": "E1001",
        "name": "张三",
        "department_id": "D001",
        "department_name": "研发部",
        "role": "后端工程师",
    },
    "E1002": {
        "employee_id": "E1002",
        "name": "李四",
        "department_id": "D002",
        "department_name": "财务部",
        "role": "财务专员",
    },
}

ORDERS = {
    "O2026001": {
        "order_id": "O2026001",
        "customer": "星河科技",
        "amount": 26800,
        "status": "已发货",
    }
}

INVOICES = {
    "I2026001": {
        "invoice_id": "I2026001",
        "order_id": "O2026001",
        "amount": 26800,
        "status": "已开票",
    }
}

DEPARTMENT_BUDGETS = {
    "D001": {
        "department_id": "D001",
        "department_name": "研发部",
        "monthly_budget": 500000,
        "used_budget": 328000,
        "currency": "CNY",
    },
    "D002": {
        "department_id": "D002",
        "department_name": "财务部",
        "monthly_budget": 200000,
        "used_budget": 126000,
        "currency": "CNY",
    },
}


@app.get("/employees/{employee_id}")
def get_employee(employee_id: str):
    employee = EMPLOYEES.get(employee_id)

    if employee is None:
        raise HTTPException(
            status_code=404,
            detail=f"员工 {employee_id} 不存在",
        )

    return employee


@app.get("/orders/{order_id}")
def get_order(order_id: str):
    order = ORDERS.get(order_id)

    if order is None:
        raise HTTPException(
            status_code=404,
            detail=f"订单 {order_id} 不存在",
        )

    return order


@app.get("/invoices/{invoice_id}")
def get_invoice(invoice_id: str):
    invoice = INVOICES.get(invoice_id)

    if invoice is None:
        raise HTTPException(
            status_code=404,
            detail=f"发票 {invoice_id} 不存在",
        )

    return invoice


@app.get("/departments/{department_id}/budget")
def get_department_budget(department_id: str):
    budget = DEPARTMENT_BUDGETS.get(department_id)

    if budget is None:
        raise HTTPException(
            status_code=404,
            detail=f"部门 {department_id} 的预算信息不存在",
        )

    return budget