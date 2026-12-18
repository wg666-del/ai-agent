from app.ai_permissions.policies import TOOL_POLICIES
from app.ai_permissions.schemas import (
    PermissionCheckResult,
    PermissionDecision,
    RiskLevel,
    UserContext,
)


class ToolPermissionGuard:
    def check_tool_call(
        self,
        context: UserContext,
        tool_name: str,
        arguments: dict,
    ) -> PermissionCheckResult:
        policy = next(
            (
                item for item in TOOL_POLICIES
                if item.tool_name == tool_name
            ),
            None,
        )

        if not policy:
            return PermissionCheckResult(
                decision=PermissionDecision.DENY,
                allowed=False,
                reason=f"工具未注册权限策略：{tool_name}",
            )

        if not set(context.roles) & set(policy.allowed_roles):
            return PermissionCheckResult(
                decision=PermissionDecision.DENY,
                allowed=False,
                reason=f"当前角色无权调用工具：{tool_name}",
                matched_policy=tool_name,
            )

        missing_permissions = [
            permission
            for permission in policy.required_permissions
            if permission not in context.permissions
        ]

        if missing_permissions:
            return PermissionCheckResult(
                decision=PermissionDecision.DENY,
                allowed=False,
                reason=f"缺少工具权限：{missing_permissions}",
                matched_policy=tool_name,
            )

        if policy.requires_approval or policy.risk_level == RiskLevel.HIGH:
            return PermissionCheckResult(
                decision=PermissionDecision.NEED_APPROVAL,
                allowed=False,
                reason=f"高风险工具需要审批：{tool_name}",
                required_approval=True,
                matched_policy=tool_name,
            )

        return PermissionCheckResult(
            decision=PermissionDecision.ALLOW,
            allowed=True,
            reason=f"工具调用权限通过：{tool_name}",
            matched_policy=tool_name,
        )