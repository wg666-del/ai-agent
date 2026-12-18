from app.ai_permissions.policies import MCP_POLICIES
from app.ai_permissions.schemas import (
    PermissionCheckResult,
    PermissionDecision,
    RiskLevel,
    UserContext,
)


class MCPPermissionGuard:
    def check_mcp_tool_call(
        self,
        context: UserContext,
        server_name: str,
        tool_name: str,
        arguments: dict,
    ) -> PermissionCheckResult:
        policy = next(
            (
                item for item in MCP_POLICIES
                if item.server_name == server_name
                and item.tool_name == tool_name
            ),
            None,
        )

        if not policy:
            return PermissionCheckResult(
                decision=PermissionDecision.DENY,
                allowed=False,
                reason=f"MCP Tool 未注册权限策略：{server_name}.{tool_name}",
            )

        return self._check_policy(
            context=context,
            policy=policy,
            resource_name=f"{server_name}.{tool_name}",
        )

    def check_mcp_resource_read(
        self,
        context: UserContext,
        server_name: str,
        resource_uri: str,
    ) -> PermissionCheckResult:
        policy = next(
            (
                item for item in MCP_POLICIES
                if item.server_name == server_name
                and item.resource_uri == resource_uri
            ),
            None,
        )

        if not policy:
            return PermissionCheckResult(
                decision=PermissionDecision.DENY,
                allowed=False,
                reason=f"MCP Resource 未注册权限策略：{server_name}.{resource_uri}",
            )

        return self._check_policy(
            context=context,
            policy=policy,
            resource_name=f"{server_name}.{resource_uri}",
        )

    def _check_policy(
        self,
        context: UserContext,
        policy,
        resource_name: str,
    ) -> PermissionCheckResult:
        if not set(context.roles) & set(policy.allowed_roles):
            return PermissionCheckResult(
                decision=PermissionDecision.DENY,
                allowed=False,
                reason=f"当前角色无权访问 MCP 资源：{resource_name}",
                matched_policy=resource_name,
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
                reason=f"缺少 MCP 权限：{missing_permissions}",
                matched_policy=resource_name,
            )

        if policy.requires_approval or policy.risk_level == RiskLevel.HIGH:
            return PermissionCheckResult(
                decision=PermissionDecision.NEED_APPROVAL,
                allowed=False,
                reason=f"高风险 MCP 操作需要审批：{resource_name}",
                required_approval=True,
                matched_policy=resource_name,
            )

        return PermissionCheckResult(
            decision=PermissionDecision.ALLOW,
            allowed=True,
            reason=f"MCP 权限通过：{resource_name}",
            matched_policy=resource_name,
        )