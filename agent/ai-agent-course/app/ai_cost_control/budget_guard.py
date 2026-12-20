from app.ai_cost_control.pricing import pricing_service
from app.ai_cost_control.schemas import AgentRunCostPlan


class BudgetGuard:
    def create_plan(
        self,
        user_input: str,
        estimated_input_tokens: int,
        requested_model: str,
        user_tier: str = "standard",
    ) -> AgentRunCostPlan:
        warnings: list[str] = []
        selected_model = requested_model
        degraded = False

        estimated_output_tokens = self._estimate_output_tokens(
            user_input=user_input,
            input_tokens=estimated_input_tokens,
        )

        if estimated_input_tokens > 6000 and user_tier != "enterprise":
            selected_model = "demo-fast-model"
            degraded = True
            warnings.append(
                "输入过长且用户不是 enterprise，已降级到 demo-fast-model。"
            )

        if "深度研究" in user_input or "完整报告" in user_input:
            max_tool_calls = 8
            max_rag_chunks = 8
        else:
            max_tool_calls = 3
            max_rag_chunks = 4

        estimated_cost = pricing_service.estimate_cost(
            model=selected_model,
            input_tokens=estimated_input_tokens,
            output_tokens=estimated_output_tokens,
        )

        if estimated_cost > 0.05 and user_tier == "free":
            selected_model = "demo-fast-model"
            degraded = True
            warnings.append(
                "预估成本超过免费用户阈值，已切换低成本模型。"
            )

        return AgentRunCostPlan(
            user_input=user_input,
            estimated_input_tokens=estimated_input_tokens,
            estimated_output_tokens=estimated_output_tokens,
            max_tool_calls=max_tool_calls,
            max_rag_chunks=max_rag_chunks,
            selected_model=selected_model,
            degraded=degraded,
            warnings=warnings,
        )

    def _estimate_output_tokens(
        self,
        user_input: str,
        input_tokens: int,
    ) -> int:
        if "报告" in user_input or "方案" in user_input:
            return min(3000, max(800, input_tokens // 2))

        return min(1200, max(300, input_tokens // 3))


budget_guard = BudgetGuard()