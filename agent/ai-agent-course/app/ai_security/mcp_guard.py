from app.ai_security.rules import MCP_POLICIES
from app.ai_security.schemas import (
    MCPCallRequest,
    RiskLevel,
    SecurityCheckResult,
    SecurityContext,
    SecurityDecision,
    SecurityIssue,
    SecurityRiskType,
)


class MCPSecurityGuard:
    def check_mcp_call(
        self,
        context: SecurityContext,
        request: MCPCallRequest,
    ) -> SecurityCheckResult:
        policy = self._find_policy(request)

        resource_name = (
            f"{request.server_name}.{request.tool_name}"
            if request.tool_name
            else f"{request.server_name}.{request.resource_uri}"
        )

        if not policy:
            return SecurityCheckResult(
                decision=SecurityDecision.BLOCK,
                allowed=False,
                issues=[
                    SecurityIssue(
                        risk_type=SecurityRiskType.MCP_PERMISSION_VIOLATION,
                        level=RiskLevel.HIGH,
                        message=f"MCP 调用不在白名单中：{resource_name}",
                        evidence=resource_name,
                    )
                ],
            )

        if not set(context.roles) & set(policy.allowed_roles):
            return SecurityCheckResult(
                decision=SecurityDecision.BLOCK,
                allowed=False,
                issues=[
                    SecurityIssue(
                        risk_type=SecurityRiskType.MCP_PERMISSION_VIOLATION,
                        level=RiskLevel.HIGH,
                        message=f"当前角色无权访问 MCP：{resource_name}",
                        evidence=resource_name,
                    )
                ],
            )

        missing_permissions = [
            permission
            for permission in policy.required_permissions
            if permission not in context.permissions
        ]

        if missing_permissions:
            return SecurityCheckResult(
                decision=SecurityDecision.BLOCK,
                allowed=False,
                issues=[
                    SecurityIssue(
                        risk_type=SecurityRiskType.MCP_PERMISSION_VIOLATION,
                        level=RiskLevel.HIGH,
                        message=f"缺少 MCP 权限：{missing_permissions}",
                        evidence=resource_name,
                    )
                ],
            )

        if policy.requires_approval or policy.risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]:
            return SecurityCheckResult(
                decision=SecurityDecision.NEED_APPROVAL,
                allowed=False,
                issues=[
                    SecurityIssue(
                        risk_type=SecurityRiskType.MCP_PERMISSION_VIOLATION,
                        level=policy.risk_level,
                        message=f"高风险 MCP 调用需要审批：{resource_name}",
                        evidence=resource_name,
                    )
                ],
                metadata={
                    "mcp_policy": policy,
                },
            )

        return SecurityCheckResult(
            decision=SecurityDecision.ALLOW,
            allowed=True,
            issues=[],
            metadata={
                "mcp_policy": policy,
            },
        )

    def _find_policy(
        self,
        request: MCPCallRequest,
    ):
        for policy in MCP_POLICIES:
            if policy.server_name != request.server_name:
                continue

            if request.tool_name and policy.tool_name == request.tool_name:
                return policy

            if request.resource_uri and policy.resource_uri == request.resource_uri:
                return policy

        return None