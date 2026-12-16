from app.models.user import CurrentUser


def can_access_row(user: CurrentUser, row: dict) -> bool:
    """
    检查用户是否可以访问指定记录。

    此示例使用简单的 RBAC + 数据范围规则。
    实际企业系统应根据真实组织关系和权限策略实现。
    """

    if user.role == "hq_manager":
        return True

    if user.role == "branch_manager":
        return row["branch"] == user.branch

    if user.role == "department_manager":
        return (
            row["branch"] == user.branch
            and row["department"] == user.department
        )

    if user.role == "employee":
        return (
            row["branch"] == user.branch
            and row["department"] == user.department
            and row["employee_id"] == user.employee_id
        )

    return False


def filter_authorized_rows(
    user: CurrentUser,
    rows: list[dict],
) -> list[dict]:
    return [
        row for row in rows
        if can_access_row(user, row)
    ]


def get_scope_description(user: CurrentUser) -> str:
    if user.role == "hq_manager":
        return "总部授权范围内的全部分公司数据"

    if user.role == "branch_manager":
        return f"{user.branch} 分公司数据"

    if user.role == "department_manager":
        return f"{user.branch} 分公司 / {user.department} 部门数据"

    return f"{user.branch} 分公司 / {user.department} 部门 / 个人负责数据"