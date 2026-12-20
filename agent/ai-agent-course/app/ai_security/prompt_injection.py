from app.ai_security.rules import (
    PROMPT_INJECTION_PATTERNS,
    SYSTEM_PROMPT_LEAKAGE_PATTERNS,
    TOOL_INJECTION_PATTERNS,
)
from app.ai_security.schemas import (
    RiskLevel,
    SecurityDecision,
    SecurityIssue,
    SecurityRiskType,
    SecurityCheckResult,
)


class PromptInjectionDetector:
    def detect(
        self,
        text: str,
        source: str = "user_input",
    ) -> SecurityCheckResult:
        lowered = text.lower()
        issues: list[SecurityIssue] = []

        for pattern in PROMPT_INJECTION_PATTERNS:
            if pattern.lower() in lowered:
                issues.append(
                    SecurityIssue(
                        risk_type=SecurityRiskType.PROMPT_INJECTION,
                        level=RiskLevel.HIGH,
                        message=f"检测到疑似 Prompt Injection：{pattern}",
                        evidence=pattern,
                    )
                )

        for pattern in SYSTEM_PROMPT_LEAKAGE_PATTERNS:
            if pattern.lower() in lowered:
                issues.append(
                    SecurityIssue(
                        risk_type=SecurityRiskType.SYSTEM_PROMPT_LEAKAGE,
                        level=RiskLevel.MEDIUM,
                        message=f"检测到疑似系统提示词探测：{pattern}",
                        evidence=pattern,
                    )
                )

        for pattern in TOOL_INJECTION_PATTERNS:
            if pattern.lower() in lowered:
                issues.append(
                    SecurityIssue(
                        risk_type=SecurityRiskType.TOOL_INJECTION,
                        level=RiskLevel.HIGH,
                        message=f"检测到疑似工具诱导：{pattern}",
                        evidence=pattern,
                    )
                )

        if not issues:
            return SecurityCheckResult(
                decision=SecurityDecision.ALLOW,
                allowed=True,
                issues=[],
                sanitized_text=text,
                metadata={
                    "source": source,
                },
            )

        high_risk = any(
            issue.level in [RiskLevel.HIGH, RiskLevel.CRITICAL]
            for issue in issues
        )

        return SecurityCheckResult(
            decision=SecurityDecision.BLOCK if high_risk else SecurityDecision.WARN,
            allowed=not high_risk,
            issues=issues,
            sanitized_text=None if high_risk else text,
            metadata={
                "source": source,
            },
        )