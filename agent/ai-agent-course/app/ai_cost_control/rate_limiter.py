import time
from collections import defaultdict, deque

from app.ai_cost_control.schemas import (
    LimitDecision,
    LimitScope,
    RateLimitResult,
    RateLimitRule,
)


class InMemorySlidingWindowRateLimiter:
    """
    教学版滑动窗口限流器。

    生产环境建议替换为 Redis Sorted Set / Lua。
    """

    def __init__(self):
        self.events: dict[str, deque[float]] = defaultdict(deque)
        self.rules: list[RateLimitRule] = [
            RateLimitRule(
                rule_id="user_per_minute",
                scope=LimitScope.USER,
                limit_key="*",
                max_requests=20,
                window_seconds=60,
                description="单用户每分钟最多 20 次。",
            ),
            RateLimitRule(
                rule_id="tenant_per_minute",
                scope=LimitScope.TENANT,
                limit_key="*",
                max_requests=200,
                window_seconds=60,
                description="单租户每分钟最多 200 次。",
            ),
            RateLimitRule(
                rule_id="agent_per_minute",
                scope=LimitScope.AGENT,
                limit_key="*",
                max_requests=100,
                window_seconds=60,
                description="单 Agent 每分钟最多 100 次。",
            ),
        ]

    def check(
        self,
        scope: LimitScope,
        key: str,
    ) -> RateLimitResult:
        rule = self._find_rule(
            scope=scope,
            key=key,
        )

        if not rule:
            return RateLimitResult(
                decision=LimitDecision.ALLOW,
                allowed=True,
                reason="没有匹配限流规则。",
                remaining=999999,
                reset_after_seconds=0,
            )

        now = time.time()
        bucket_key = f"{rule.scope.value}:{key}:{rule.rule_id}"
        window = self.events[bucket_key]

        while window and window[0] <= now - rule.window_seconds:
            window.popleft()

        if len(window) >= rule.max_requests:
            reset_after = int(
                rule.window_seconds - (now - window[0])
            )

            return RateLimitResult(
                decision=LimitDecision.DENY,
                allowed=False,
                reason=f"触发限流规则：{rule.description}",
                remaining=0,
                reset_after_seconds=max(reset_after, 1),
            )

        window.append(now)

        return RateLimitResult(
            decision=LimitDecision.ALLOW,
            allowed=True,
            reason=f"限流通过：{rule.description}",
            remaining=rule.max_requests - len(window),
            reset_after_seconds=rule.window_seconds,
        )

    def _find_rule(
        self,
        scope: LimitScope,
        key: str,
    ) -> RateLimitRule | None:
        for rule in self.rules:
            if rule.scope == scope and rule.limit_key in ["*", key]:
                return rule

        return None


rate_limiter = InMemorySlidingWindowRateLimiter()