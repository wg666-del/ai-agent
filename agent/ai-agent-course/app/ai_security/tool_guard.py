from collections import defaultdict

from app.ai_security.rules import TOOL_POLICIES
from app.ai_security.schemas import (
    RiskLevel,
    SecurityCheckResult,
    SecurityContext,
    SecurityDecision,
    SecurityIssue,
    SecurityRiskType,
    ToolCallRequest,
)


class ToolSecurityGuard:
    def __init__(self):
        self.run_call_counts: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))

    def check_tool_call(
        self,
        context: SecurityContext,
        request: ToolCallRequest,
    ) -> SecurityCheckResult:
        policy = TOOL_POLICIES.get(request.tool_name)

        if not policy:
            return SecurityCheckResult(
                decision=SecurityDecision.BLOCK,
                allowed=False,
                issues=[
                    SecurityIssue(
                        risk_type=SecurityRiskType.EXCESSIVE_AGENCY,
                        level=RiskLevel.HIGH,
                        message=f"工具不在白名单中：{request.tool_name}",
                        evidence=request.tool_name,
                    )
                ],
            )

        if not set(context.roles) & set(policy.allowed_roles):
            return SecurityCheckResult(
                decision=SecurityDecision.BLOCK,
                allowed=False,
                issues=[
                    SecurityIssue(
                        risk_type=SecurityRiskType.EXCESSIVE_AGENCY,
                        level=RiskLevel.HIGH,
                        message=f"当前角色无权调用工具：{request.tool_name}",
                        evidence=request.tool_name,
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
                        risk_type=SecurityRiskType.EXCESSIVE_AGENCY,
                        level=RiskLevel.HIGH,
                        message=f"缺少工具权限：{missing_permissions}",
                        evidence=request.tool_name,
                    )
                ],
            )

        count = self.run_call_counts[context.run_id][request.tool_name]

        if count >= policy.max_calls_per_run:
            return SecurityCheckResult(
                decision=SecurityDecision.BLOCK,
                allowed=False,
                issues=[
                    SecurityIssue(
                        risk_type=SecurityRiskType.UNBOUNDED_CONSUMPTION,
                        level=RiskLevel.HIGH,
                        message=f"工具调用次数超过限制：{request.tool_name}",
                        evidence=f"count={count}",
                    )
                ],
            )

        if policy.requires_approval or policy.risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]:
            return SecurityCheckResult(
                decision=SecurityDecision.NEED_APPROVAL,
                allowed=False,
                issues=[
                    SecurityIssue(
                        risk_type=SecurityRiskType.EXCESSIVE_AGENCY,
                        level=policy.risk_level,
                        message=f"高风险工具需要审批：{request.tool_name}",
                        evidence=request.tool_name,
                    )
                ],
                metadata={
                    "tool_policy": policy,
                },
            )

        self.run_call_counts[context.run_id][request.tool_name] += 1

        return SecurityCheckResult(
            decision=SecurityDecision.ALLOW,
            allowed=True,
            issues=[],
            metadata={
                "tool_policy": policy,
            },
        )

    def mark_approved_call(
        self,
        context: SecurityContext,
        tool_name: str,
    ) -> None:
        self.run_call_counts[context.run_id][tool_name] += 1