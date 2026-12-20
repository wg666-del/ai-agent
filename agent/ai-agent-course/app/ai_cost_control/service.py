import uuid
from dataclasses import asdict

from app.ai_cost_control.budget_guard import budget_guard
from app.ai_cost_control.cost_tracker import cost_tracker
from app.ai_cost_control.pricing import pricing_service
from app.ai_cost_control.quota import quota_service
from app.ai_cost_control.rate_limiter import rate_limiter
from app.ai_cost_control.schemas import (
    CostControlRunResult,
    LimitScope,
    TokenUsage,
    UsageContext,
)
from app.ai_cost_control.token_counter import token_counter


class AICostControlService:
    def estimate_tokens(
        self,
        text: str,
    ) -> dict:
        tokens = token_counter.estimate_tokens(text)

        return {
            "text": text,
            "estimated_tokens": tokens,
        }

    def estimate_cost(
        self,
        model: str,
        input_tokens: int,
        output_tokens: int,
        cached_input_tokens: int = 0,
        reasoning_tokens: int = 0,
    ) -> dict:
        cost = pricing_service.estimate_cost(
            model=model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cached_input_tokens=cached_input_tokens,
            reasoning_tokens=reasoning_tokens,
        )

        return {
            "model": model,
            "input_tokens": input_tokens,
            "cached_input_tokens": cached_input_tokens,
            "output_tokens": output_tokens,
            "reasoning_tokens": reasoning_tokens,
            "estimated_cost": cost,
        }

    def check_rate_limit(
        self,
        scope: str,
        key: str,
    ) -> dict:
        result = rate_limiter.check(
            scope=LimitScope(scope),
            key=key,
        )

        return asdict(result)

    def run_with_cost_control(
        self,
        user_input: str,
        tenant_id: str = "tenant_001",
        user_id: str = "user_001",
        agent_id: str = "customer_service_agent",
        requested_model: str = "demo-smart-model",
        user_tier: str = "standard",
    ) -> dict:
        trace: list[str] = []

        context = UsageContext(
            tenant_id=tenant_id,
            user_id=user_id,
            agent_id=agent_id,
            run_id=f"run_{uuid.uuid4().hex[:12]}",
            model=requested_model,
            provider="demo-provider",
        )

        trace.append("创建 UsageContext。")

        user_rate_limit = rate_limiter.check(
            scope=LimitScope.USER,
            key=user_id,
        )
        trace.append(f"用户限流检查：{user_rate_limit.reason}")

        if not user_rate_limit.allowed:
            result = CostControlRunResult(
                context=context,
                plan=budget_guard.create_plan(
                    user_input=user_input,
                    estimated_input_tokens=0,
                    requested_model=requested_model,
                    user_tier=user_tier,
                ),
                rate_limit=user_rate_limit,
                quota_check=quota_service.check_and_reserve(
                    scope=LimitScope.USER,
                    key=user_id,
                    estimated_tokens=0,
                    estimated_cost=0,
                ),
                cost_record=None,
                final_answer="请求过于频繁，请稍后再试。",
                trace=trace,
            )
            return asdict(result)

        estimated_input_tokens = token_counter.estimate_tokens(
            user_input
        )
        trace.append(f"预估输入 tokens：{estimated_input_tokens}")

        plan = budget_guard.create_plan(
            user_input=user_input,
            estimated_input_tokens=estimated_input_tokens,
            requested_model=requested_model,
            user_tier=user_tier,
        )
        trace.append(f"创建成本计划，selected_model={plan.selected_model}")

        context.model = plan.selected_model

        estimated_cost = pricing_service.estimate_cost(
            model=plan.selected_model,
            input_tokens=plan.estimated_input_tokens,
            output_tokens=plan.estimated_output_tokens,
        )
        trace.append(f"预估本次成本：{estimated_cost}")

        quota_check = quota_service.check_and_reserve(
            scope=LimitScope.USER,
            key=user_id,
            estimated_tokens=plan.estimated_input_tokens + plan.estimated_output_tokens,
            estimated_cost=estimated_cost,
        )
        trace.append(f"配额检查：{quota_check.reason}")

        if not quota_check.allowed:
            result = CostControlRunResult(
                context=context,
                plan=plan,
                rate_limit=user_rate_limit,
                quota_check=quota_check,
                cost_record=None,
                final_answer="今日 AI 使用额度已用完，请明天再试或联系管理员提升额度。",
                trace=trace,
            )
            return asdict(result)

        # 教学版模拟模型输出。
        fake_answer = (
            "这是一次经过限流和成本控制的 AI Agent 回答。"
            f"本次选择模型：{plan.selected_model}。"
            f"最大工具调用次数：{plan.max_tool_calls}。"
            f"最大 RAG Chunk 数：{plan.max_rag_chunks}。"
        )

        actual_output_tokens = token_counter.estimate_tokens(
            fake_answer
        )

        token_usage = TokenUsage(
            input_tokens=plan.estimated_input_tokens,
            output_tokens=actual_output_tokens,
        )

        cost_record = cost_tracker.record_llm_usage(
            context=context,
            token_usage=token_usage,
            metadata={
                "requested_model": requested_model,
                "degraded": plan.degraded,
                "warnings": plan.warnings,
            },
        )
        trace.append(f"记录成本：{cost_record.estimated_cost}")

        result = CostControlRunResult(
            context=context,
            plan=plan,
            rate_limit=user_rate_limit,
            quota_check=quota_check,
            cost_record=cost_record,
            final_answer=fake_answer,
            trace=trace,
        )

        return asdict(result)

    def list_cost_records(self) -> list[dict]:
        return cost_tracker.list_records()

    def cost_summary(self) -> dict:
        return {
            "by_tenant": cost_tracker.summary_by_tenant(),
            "by_agent": cost_tracker.summary_by_agent(),
        }


ai_cost_control_service = AICostControlService()