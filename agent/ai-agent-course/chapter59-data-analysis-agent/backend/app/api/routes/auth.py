from fastapi import APIRouter

from app.api.deps import DEMO_USERS

router = APIRouter(prefix="/auth", tags=["auth"])


@router.get("/demo-users")
def get_demo_users() -> list[dict]:
    """
    仅用于教学环境展示可切换的演示身份。
    生产环境不能通过此接口提供身份切换能力。
    """

    return [
        {
            "user_id": user.user_id,
            "role": user.role,
            "branch": user.branch,
            "department": user.department,
        }
        for user in DEMO_USERS.values()
    ]