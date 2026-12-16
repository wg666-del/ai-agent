from fastapi import Header, HTTPException

from app.models.user import CurrentUser


DEMO_USERS = {
    "hq_manager": CurrentUser(
        user_id="hq_manager",
        role="hq_manager",
    ),
    "east_manager": CurrentUser(
        user_id="east_manager",
        role="branch_manager",
        branch="east",
    ),
    "east_sales_manager": CurrentUser(
        user_id="east_sales_manager",
        role="department_manager",
        branch="east",
        department="sales",
    ),
    "employee_001": CurrentUser(
        user_id="employee_001",
        role="employee",
        branch="east",
        department="sales",
        employee_id="employee_001",
    ),
}


async def get_current_user(
    x_demo_user: str = Header(
        default="employee_001",
        alias="X-Demo-User",
    ),
) -> CurrentUser:
    """
    本地演示身份解析。

    生产环境必须替换成 JWT / SSO 等真实认证方式，
    不能相信客户端任意传入的用户 ID。
    """

    user = DEMO_USERS.get(x_demo_user)

    if not user:
        raise HTTPException(
            status_code=401,
            detail="演示用户不存在",
        )

    return user