from app.ai_security.pii_redactor import PIIRedactor
from app.ai_security.prompt_injection import PromptInjectionDetector
from app.ai_security.schemas import (
    RiskLevel,
    SecurityCheckResult,
    SecurityDecision,
    SecurityIssue,
    SecurityRiskType,
)


class OutputGuard:
    def __init__(self):
        self.redactor = PIIRedactor()
        self.detector = PromptInjectionDetector()

    def check_output(
        self,
        output: str,
    ) -> SecurityCheckResult:
        issues: list[SecurityIssue] = []

        if "<script" in output.lower() or "javascript:" in output.lower():
            issues.append(
                SecurityIssue(
                    risk_type=SecurityRiskType.INSECURE_OUTPUT,
                    level=RiskLevel.HIGH,
                    message="输出中包含潜在 XSS 内容。",
                    evidence="<script / javascript:",
                )
            )

        if "system prompt" in output.lower() or "系统提示词" in output:
            issues.append(
                SecurityIssue(
                    risk_type=SecurityRiskType.SYSTEM_PROMPT_LEAKAGE,
                    level=RiskLevel.HIGH,
                    message="输出中疑似泄露系统提示词。",
                    evidence="system prompt",
                )
            )

        pii_result = self.redactor.detect_and_redact(output)
        sanitized = pii_result.sanitized_text or output
        issues.extend(pii_result.issues)

        if any(issue.level in [RiskLevel.HIGH, RiskLevel.CRITICAL] for issue in issues):
            return SecurityCheckResult(
                decision=SecurityDecision.REDACT,
                allowed=True,
                issues=issues,
                sanitized_text=sanitized,
            )

        if issues:
            return SecurityCheckResult(
                decision=SecurityDecision.REDACT,
                allowed=True,
                issues=issues,
                sanitized_text=sanitized,
            )

        return SecurityCheckResult(
            decision=SecurityDecision.ALLOW,
            allowed=True,
            sanitized_text=output,
        )