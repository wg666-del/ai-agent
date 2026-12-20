from collections import defaultdict

from app.ai_cost_control.schemas import (
    LimitDecision,
    LimitScope,
    QuotaCheckResult,
    QuotaRule,
    QuotaUsage,
)


class InMemoryQuotaService:
    """
    教学版配额服务。

    生产环境建议：
    1. quota_rules 存 PostgreSQL
    2. quota_usage 热数据放 Redis
    3. cost_records 做最终账本
    """

    def __init__(self):
        self.rules: list[QuotaRule] = [
            QuotaRule(
                quota_id="tenant_default",
                scope=LimitScope.TENANT,
                limit_key="*",
                daily_token_limit=200_000,
                daily_cost_limit=5.0,
                monthly_cost_limit=100.0,
            ),
            QuotaRule(
                quota_id="user_default",
                scope=LimitScope.USER,
                limit_key="*",
                daily_token_limit=20_000,
                daily_cost_limit=1.0,
                monthly_cost_limit=20.0,
            ),
        ]

        self.usage: dict[str, QuotaUsage] = defaultdict(QuotaUsage)

    def check_and_reserve(
        self,
        scope: LimitScope,
        key: str,
        estimated_tokens: int,
        estimated_cost: float,
    ) -> QuotaCheckResult:
        rule = self._find_rule(
            scope=scope,
            key=key,
        )

        if not rule:
            return QuotaCheckResult(
                decision=LimitDecision.ALLOW,
                allowed=True,
                reason="没有匹配配额规则。",
                usage=QuotaUsage(),
                estimated_new_cost=estimated_cost,
            )

        usage_key = f"{rule.scope.value}:{key}:{rule.quota_id}"
        usage = self.usage[usage_key]

        if usage.tokens_used_today + estimated_tokens > rule.daily_token_limit:
            return QuotaCheckResult(
                decision=LimitDecision.DENY,
                allowed=False,
                reason="超过每日 Token 配额。",
                usage=usage,
                estimated_new_cost=estimated_cost,
            )

        if usage.cost_used_today + estimated_cost > rule.daily_cost_limit:
            return QuotaCheckResult(
                decision=LimitDecision.DENY,
                allowed=False,
                reason="超过每日成本预算。",
                usage=usage,
                estimated_new_cost=estimated_cost,
            )

        if usage.cost_used_month + estimated_cost > rule.monthly_cost_limit:
            return QuotaCheckResult(
                decision=LimitDecision.DENY,
                allowed=False,
                reason="超过每月成本预算。",
                usage=usage,
                estimated_new_cost=estimated_cost,
            )

        usage.tokens_used_today += estimated_tokens
        usage.cost_used_today = round(
            usage.cost_used_today + estimated_cost,
            8,
        )
        usage.cost_used_month = round(
            usage.cost_used_month + estimated_cost,
            8,
        )

        return QuotaCheckResult(
            decision=LimitDecision.ALLOW,
            allowed=True,
            reason="配额检查通过，已预留预算。",
            usage=usage,
            estimated_new_cost=estimated_cost,
        )

    def _find_rule(
        self,
        scope: LimitScope,
        key: str,
    ) -> QuotaRule | None:
        for rule in self.rules:
            if rule.scope == scope and rule.limit_key in ["*", key]:
                return rule

        return None


quota_service = InMemoryQuotaService()