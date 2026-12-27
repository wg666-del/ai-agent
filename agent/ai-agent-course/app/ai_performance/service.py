import asyncio
from dataclasses import asdict

from app.ai_performance.cache import ai_cache
from app.ai_performance.context_optimizer import context_optimizer
from app.ai_performance.parallel_executor import parallel_tool_executor
from app.ai_performance.performance_profiler import performance_profiler
from app.ai_performance.prompt_optimizer import prompt_optimizer
from app.ai_performance.rag_optimizer import rag_optimizer
from app.ai_performance.schemas import (
    ContextItem,
    OptimizationDecision,
    PerformanceMetric,
    PerformanceRunResult,
)
from app.ai_performance.streaming import streaming_simulator
from app.ai_performance.token_budget import token_budget_manager


class AIPerformanceService:
    def token_budget_demo(self) -> dict:
        budget = token_budget_manager.default_budget()

        usage = token_budget_manager.calculate_usage(
            budget=budget,
            system_prompt="你是企业客服 Agent，负责回答订单、物流和售后问题。",
            history=["用户：订单可以退款吗？", "助手：未发货订单可以申请退款。"] * 20,
            rag_context=["退款规则：未发货订单可退款，已发货订单走售后。"] * 10,
            tool_results=["订单状态：未发货。"],
            memory=["用户偏好：回答要简洁。"],
        )

        return {
            "budget": asdict(budget),
            "usage": asdict(usage),
        }

    def optimize_prompt(
        self,
        prompt: str,
    ) -> dict:
        return asdict(
            prompt_optimizer.optimize_system_prompt(prompt)
        )

    def trim_context_demo(self) -> dict:
        items = [
            ContextItem(
                item_id="system",
                kind="system",
                content="你是企业客服 Agent。",
                priority=10,
            ),
            ContextItem(
                item_id="rag_001",
                kind="rag",
                content="退款规则：未发货订单可以申请退款。",
                priority=8,
            ),
            ContextItem(
                item_id="rag_002",
                kind="rag",
                content="物流规则：超过 7 天未更新可申请人工排查。" * 80,
                priority=5,
            ),
            ContextItem(
                item_id="history_001",
                kind="history",
                content="用户历史对话：" + "历史消息。" * 200,
                priority=2,
            ),
            ContextItem(
                item_id="tool_001",
                kind="tool_result",
                content="订单 10001 当前状态：未发货。",
                priority=9,
            ),
        ]

        result = context_optimizer.trim_by_budget(
            items=items,
            budget=800,
        )

        return asdict(result)

    def rag_plan(
        self,
        query: str,
    ) -> dict:
        return asdict(
            rag_optimizer.create_plan(query)
        )

    async def parallel_tool_demo(self) -> dict:
        serial_results, serial_latency = await parallel_tool_executor.run_serial()
        parallel_results, parallel_latency = await parallel_tool_executor.run_parallel()

        return {
            "serial_latency_ms": serial_latency,
            "parallel_latency_ms": parallel_latency,
            "saved_latency_ms": serial_latency - parallel_latency,
            "serial_results": [
                asdict(item)
                for item in serial_results
            ],
            "parallel_results": [
                asdict(item)
                for item in parallel_results
            ],
        }

    async def streaming_demo(self) -> dict:
        answer = "根据订单状态和退款规则，订单 10001 当前未发货，可以申请退款。"

        events = await streaming_simulator.collect_events(answer)

        return {
            "events": [
                asdict(event)
                for event in events
            ],
            "event_count": len(events),
        }

    async def run_full_performance_flow(
        self,
        user_input: str,
    ) -> dict:
        performance_profiler.clear()
        trace: list[str] = []

        complexity = rag_optimizer.classify_complexity(user_input)
        trace.append(f"任务复杂度：{complexity.value}")

        with performance_profiler.measure("prompt.optimize"):
            prompt_result = prompt_optimizer.optimize_system_prompt(
                """
你是一个非常专业、非常严谨、非常擅长企业级业务分析的人工智能助手。
请不要输出任何和问题无关的内容。
请严格遵守以上规则。
请保持专业。
请严格遵守以上规则。
请保持专业。
"""
            )
        trace.append(f"Prompt 优化节省 tokens：{prompt_result.saved_tokens}")

        budget = token_budget_manager.default_budget()

        context_result = context_optimizer.trim_by_budget(
            items=[
                ContextItem(
                    item_id="system",
                    kind="system",
                    content=prompt_result.optimized_prompt,
                    priority=10,
                ),
                ContextItem(
                    item_id="rag_refund",
                    kind="rag",
                    content="未发货订单可以申请退款，已发货订单需要走售后流程。",
                    priority=9,
                ),
                ContextItem(
                    item_id="history",
                    kind="history",
                    content="用户历史对话：" + "历史消息。" * 300,
                    priority=2,
                ),
                ContextItem(
                    item_id="tool_order",
                    kind="tool_result",
                    content="订单 10001 当前状态：未发货。",
                    priority=9,
                ),
            ],
            budget=budget.history_budget + budget.rag_budget,
        )
        trace.append(
            f"Context 裁剪：保留 {len(context_result.kept_items)}，丢弃 {len(context_result.dropped_items)}"
        )

        rag_plan = rag_optimizer.create_plan(user_input)
        trace.append(
            f"RAG 计划：top_k={rag_plan.top_k}, rerank_top_n={rag_plan.rerank_top_n}"
        )

        cache_key = ai_cache.build_key(
            tenant_id="tenant_001",
            user_scope="role:customer_service",
            agent_id="customer_service_agent",
            prompt_version="prompt_v1",
            query=user_input,
        )

        cache_result = ai_cache.get(cache_key)
        trace.append(f"缓存检查：{cache_result.decision.value}")

        if cache_result.decision == OptimizationDecision.CACHE_HIT:
            final_answer = cache_result.value
            tool_results = []
        else:
            with performance_profiler.measure("tool.parallel"):
                tool_results, _ = await parallel_tool_executor.run_parallel()

            final_answer = (
                "根据订单状态和退款规则，订单 10001 当前未发货，可以申请退款。"
            )

            ai_cache.set(
                key=cache_key,
                value=final_answer,
                ttl_seconds=120,
                metadata={
                    "tenant_id": "tenant_001",
                    "agent_id": "customer_service_agent",
                },
            )

        events = await streaming_simulator.collect_events(final_answer)
        trace.append(f"Streaming 事件数量：{len(events)}")

        metrics = performance_profiler.list_metrics()
        metrics.append(
            PerformanceMetric(
                name="stream.event_count",
                value=len(events),
            )
        )
        metrics.append(
            PerformanceMetric(
                name="context.total_tokens",
                value=context_result.total_tokens,
            )
        )

        result = PerformanceRunResult(
            user_input=user_input,
            complexity=complexity,
            token_budget=budget,
            prompt_result=prompt_result,
            context_result=context_result,
            rag_plan=rag_plan,
            tool_results=tool_results,
            streaming_events=events,
            metrics=metrics,
            final_answer=final_answer,
            trace=trace,
        )

        return asdict(result)


ai_performance_service = AIPerformanceService()