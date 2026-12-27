from app.ai_performance.schemas import (
    ContextItem,
    ContextOptimizeResult,
    OptimizationDecision,
)
from app.ai_performance.token_budget import token_estimator


class ContextOptimizer:
    def trim_by_budget(
        self,
        items: list[ContextItem],
        budget: int,
    ) -> ContextOptimizeResult:
        enriched: list[ContextItem] = []

        for item in items:
            item.tokens = token_estimator.estimate(item.content)
            enriched.append(item)

        # 优先级越高越保留，同优先级下短内容优先。
        sorted_items = sorted(
            enriched,
            key=lambda item: (-item.priority, item.tokens),
        )

        kept: list[ContextItem] = []
        dropped: list[ContextItem] = []
        total = 0

        for item in sorted_items:
            if total + item.tokens <= budget:
                kept.append(item)
                total += item.tokens
            else:
                dropped.append(item)

        decision = (
            OptimizationDecision.TRIM
            if dropped
            else OptimizationDecision.KEEP
        )

        return ContextOptimizeResult(
            kept_items=kept,
            dropped_items=dropped,
            total_tokens=total,
            budget=budget,
            decision=decision,
        )


context_optimizer = ContextOptimizer()