from app.ai_performance.schemas import (
    TokenBudget,
    TokenBudgetUsage,
)


class SimpleTokenEstimator:
    def estimate(
        self,
        text: str,
    ) -> int:
        if not text:
            return 0

        chinese = sum(
            1 for char in text
            if "\u4e00" <= char <= "\u9fff"
        )
        other = len(text) - chinese

        return chinese + max(1, other // 4)


class TokenBudgetManager:
    def __init__(self):
        self.estimator = SimpleTokenEstimator()

    def default_budget(
        self,
        model_context_window: int = 16000,
    ) -> TokenBudget:
        return TokenBudget(
            total_budget=model_context_window,
            system_prompt_budget=1500,
            history_budget=2500,
            rag_budget=5000,
            tool_result_budget=2000,
            memory_budget=1000,
            output_reserved=4000,
        )

    def calculate_usage(
        self,
        budget: TokenBudget,
        system_prompt: str,
        history: list[str],
        rag_context: list[str],
        tool_results: list[str],
        memory: list[str],
    ) -> TokenBudgetUsage:
        system_tokens = self.estimator.estimate(system_prompt)
        history_tokens = sum(
            self.estimator.estimate(item)
            for item in history
        )
        rag_tokens = sum(
            self.estimator.estimate(item)
            for item in rag_context
        )
        tool_tokens = sum(
            self.estimator.estimate(item)
            for item in tool_results
        )
        memory_tokens = sum(
            self.estimator.estimate(item)
            for item in memory
        )

        total_used = (
            system_tokens
            + history_tokens
            + rag_tokens
            + tool_tokens
            + memory_tokens
            + budget.output_reserved
        )

        return TokenBudgetUsage(
            system_prompt_tokens=system_tokens,
            history_tokens=history_tokens,
            rag_tokens=rag_tokens,
            tool_result_tokens=tool_tokens,
            memory_tokens=memory_tokens,
            output_reserved=budget.output_reserved,
            total_used=total_used,
            over_budget=total_used > budget.total_budget,
        )


token_budget_manager = TokenBudgetManager()
token_estimator = token_budget_manager.estimator