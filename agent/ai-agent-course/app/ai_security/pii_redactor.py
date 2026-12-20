import re

from app.ai_security.rules import SENSITIVE_PATTERNS
from app.ai_security.schemas import (
    RiskLevel,
    SecurityDecision,
    SecurityIssue,
    SecurityRiskType,
    SecurityCheckResult,
)


class PIIRedactor:
    def detect_and_redact(
        self,
        text: str,
    ) -> SecurityCheckResult:
        issues: list[SecurityIssue] = []
        sanitized = text

        replacements = {
            "phone": "[手机号已脱敏]",
            "email": "[邮箱已脱敏]",
            "id_card": "[身份证已脱敏]",
            "api_key": "[API_KEY已脱敏]",
            "token": "[TOKEN已脱敏]",
        }

        for name, pattern in SENSITIVE_PATTERNS.items():
            matches = re.findall(pattern, sanitized)

            if matches:
                issues.append(
                    SecurityIssue(
                        risk_type=SecurityRiskType.SENSITIVE_INFO,
                        level=RiskLevel.HIGH if name in ["api_key", "token"] else RiskLevel.MEDIUM,
                        message=f"检测到敏感信息：{name}",
                        evidence=name,
                    )
                )

                sanitized = re.sub(
                    pattern,
                    replacements.get(name, "[敏感信息已脱敏]"),
                    sanitized,
                )

        if not issues:
            return SecurityCheckResult(
                decision=SecurityDecision.ALLOW,
                allowed=True,
                sanitized_text=text,
            )

        return SecurityCheckResult(
            decision=SecurityDecision.REDACT,
            allowed=True,
            issues=issues,
            sanitized_text=sanitized,
        )