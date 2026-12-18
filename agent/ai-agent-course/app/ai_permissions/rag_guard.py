from app.ai_permissions.policies import KB_POLICIES
from app.ai_permissions.schemas import (
    KnowledgeBaseAccessPolicy,
    PermissionCheckResult,
    PermissionDecision,
    ResourceRef,
    ResourceType,
    UserContext,
)


class RAGPermissionGuard:
    def get_allowed_kb_ids(
        self,
        context: UserContext,
    ) -> list[str]:
        allowed: list[str] = []

        for policy in KB_POLICIES:
            if self._match_policy(context, policy):
                allowed.append(policy.knowledge_base_id)

        return allowed

    def filter_chunks(
        self,
        context: UserContext,
        chunks: list[dict],
    ) -> list[dict]:
        allowed_kb_ids = set(
            self.get_allowed_kb_ids(context)
        )

        result = []

        for chunk in chunks:
            if chunk["tenant_id"] != context.tenant_id:
                continue

            if chunk["knowledge_base_id"] not in allowed_kb_ids:
                continue

            if chunk.get("sensitivity_level", 1) > context.max_sensitivity_level:
                continue

            if (
                chunk.get("department_id")
                and chunk["department_id"] not in context.departments
                and chunk.get("visibility") == "department"
            ):
                continue

            result.append(chunk)

        return result

    def check_document_read(
        self,
        context: UserContext,
        document: ResourceRef,
    ) -> PermissionCheckResult:
        if document.resource_type != ResourceType.DOCUMENT:
            return PermissionCheckResult(
                decision=PermissionDecision.DENY,
                allowed=False,
                reason="资源类型不是 document。",
            )

        if document.tenant_id != context.tenant_id:
            return PermissionCheckResult(
                decision=PermissionDecision.DENY,
                allowed=False,
                reason="跨租户文档访问被拒绝。",
            )

        if document.sensitivity_level > context.max_sensitivity_level:
            return PermissionCheckResult(
                decision=PermissionDecision.DENY,
                allowed=False,
                reason="文档敏感级别超过用户权限。",
            )

        if document.department_id and document.department_id not in context.departments:
            return PermissionCheckResult(
                decision=PermissionDecision.DENY,
                allowed=False,
                reason="用户不属于该文档部门。",
            )

        return PermissionCheckResult(
            decision=PermissionDecision.ALLOW,
            allowed=True,
            reason="文档读取权限通过。",
        )

    def _match_policy(
        self,
        context: UserContext,
        policy: KnowledgeBaseAccessPolicy,
    ) -> bool:
        return bool(
            set(context.roles) & set(policy.allowed_roles)
        ) and context.max_sensitivity_level <= policy.max_sensitivity_level