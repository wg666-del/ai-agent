from app.ai_permissions.schemas import (
    PermissionCheckRequest,
    PermissionCheckResult,
    PermissionDecision,
    ResourceType,
)


class PermissionEngine:
    def check(
        self,
        request: PermissionCheckRequest,
    ) -> PermissionCheckResult:
        context = request.context
        resource = request.resource

        if context.tenant_id != resource.tenant_id:
            return PermissionCheckResult(
                decision=PermissionDecision.DENY,
                allowed=False,
                reason="跨租户访问被拒绝。",
            )

        if resource.sensitivity_level > context.max_sensitivity_level:
            return PermissionCheckResult(
                decision=PermissionDecision.DENY,
                allowed=False,
                reason=(
                    f"资源敏感级别 {resource.sensitivity_level} "
                    f"超过当前用户允许级别 {context.max_sensitivity_level}。"
                ),
            )

        permission_key = self._build_permission_key(
            resource_type=resource.resource_type,
            resource_id=resource.resource_id,
            action=request.action,
        )

        if permission_key in context.permissions:
            return PermissionCheckResult(
                decision=PermissionDecision.ALLOW,
                allowed=True,
                reason=f"命中显式权限：{permission_key}",
            )

        wildcard_key = self._build_permission_key(
            resource_type=resource.resource_type,
            resource_id="*",
            action=request.action,
        )

        if wildcard_key in context.permissions:
            return PermissionCheckResult(
                decision=PermissionDecision.ALLOW,
                allowed=True,
                reason=f"命中通配权限：{wildcard_key}",
            )

        if resource.owner_user_id and resource.owner_user_id == context.user_id:
            return PermissionCheckResult(
                decision=PermissionDecision.ALLOW,
                allowed=True,
                reason="资源 owner 是当前用户。",
            )

        if (
            resource.department_id
            and resource.department_id in context.departments
            and f"{resource.resource_type.value}:department:{request.action}" in context.permissions
        ):
            return PermissionCheckResult(
                decision=PermissionDecision.ALLOW,
                allowed=True,
                reason="命中部门级权限。",
            )

        return PermissionCheckResult(
            decision=PermissionDecision.DENY,
            allowed=False,
            reason="没有匹配到权限策略。",
        )

    def _build_permission_key(
        self,
        resource_type: ResourceType,
        resource_id: str,
        action: str,
    ) -> str:
        return f"{resource_type.value}:{resource_id}:{action}"