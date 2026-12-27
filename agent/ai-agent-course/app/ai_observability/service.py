from dataclasses import asdict
from time import time

from app.ai_observability.agent_observer import agent_observer
from app.ai_observability.llm_observer import llm_observer
from app.ai_observability.mcp_observer import mcp_observer
from app.ai_observability.metrics import metrics_registry
from app.ai_observability.rag_observer import rag_observer
from app.ai_observability.schemas import (
    LLMObservation,
    MCPObservation,
    MultiAgentObservation,
    RAGObservation,
    SpanKind,
    SpanStatus,
    ToolObservation,
    TraceStatus,
    TraceSummary,
)
from app.ai_observability.tool_observer import tool_observer
from app.ai_observability.trace_collector import trace_collector


class AIObservabilityService:
    def start_demo_trace(
        self,
        tenant_id: str = "tenant_001",
        user_id: str = "user_001",
        agent_id: str = "enterprise_agent",
    ) -> dict:
        trace = trace_collector.start_trace(
            tenant_id=tenant_id,
            user_id=user_id,
            agent_id=agent_id,
        )

        return asdict(trace)

    def observe_llm_demo(
        self,
        trace_id: str,
        parent_span_id: str | None = None,
    ) -> dict:
        return llm_observer.observe_llm_call(
            trace_id=trace_id,
            parent_span_id=parent_span_id,
            observation=LLMObservation(
                provider="demo-provider",
                model="demo-smart-model",
                prompt_version="prompt_v1",
                input_tokens=1200,
                cached_input_tokens=200,
                output_tokens=500,
                cost=0.0042,
                latency_ms=850,
                stop_reason="stop",
            ),
            prompt_preview="你是企业客服 Agent，请回答用户问题。",
            response_preview="根据退款规则，未发货订单可以申请退款。",
        )

    def observe_rag_demo(
        self,
        trace_id: str,
        parent_span_id: str | None = None,
    ) -> dict:
        return rag_observer.observe_retrieval(
            trace_id=trace_id,
            parent_span_id=parent_span_id,
            observation=RAGObservation(
                query="未发货订单可以退款吗？",
                rewritten_query="未发货订单 退款规则",
                knowledge_base_ids=["kb_customer_service"],
                top_k=5,
                retrieved_chunk_ids=["chunk_001", "chunk_002", "chunk_003"],
                filtered_chunk_ids=["chunk_003"],
                rerank_scores={
                    "chunk_001": 0.92,
                    "chunk_002": 0.81,
                },
                context_tokens=860,
                latency_ms=120,
            ),
        )

    def observe_tool_demo(
        self,
        trace_id: str,
        parent_span_id: str | None = None,
    ) -> dict:
        return tool_observer.observe_tool_call(
            trace_id=trace_id,
            parent_span_id=parent_span_id,
            observation=ToolObservation(
                tool_name="query_order",
                arguments={
                    "order_id": "10001",
                },
                success=True,
                latency_ms=95,
                result_preview="订单 10001 当前状态：未发货。",
                risk_level="low",
                approved=False,
            ),
        )

    def observe_mcp_demo(
        self,
        trace_id: str,
        parent_span_id: str | None = None,
    ) -> dict:
        return mcp_observer.observe_mcp_call(
            trace_id=trace_id,
            parent_span_id=parent_span_id,
            observation=MCPObservation(
                server_name="order-mcp-server",
                tool_name="query_order_status",
                resource_uri=None,
                transport="stdio",
                success=True,
                latency_ms=140,
                result_preview="订单状态：未发货。",
                risk_level="low",
                approved=False,
            ),
        )

    def observe_multi_agent_demo(
        self,
        trace_id: str,
        parent_span_id: str | None = None,
    ) -> list[dict]:
        outputs = []

        cases = [
            MultiAgentObservation(
                supervisor_agent="supervisor_agent",
                worker_agent="research_agent",
                task_id="task_001",
                task_title="整理退款政策",
                task_status="success",
                output_preview="已整理退款政策。",
            ),
            MultiAgentObservation(
                supervisor_agent="supervisor_agent",
                worker_agent="data_agent",
                task_id="task_002",
                task_title="查询订单状态",
                task_status="success",
                output_preview="订单未发货。",
            ),
            MultiAgentObservation(
                supervisor_agent="supervisor_agent",
                worker_agent="writer_agent",
                task_id="task_003",
                task_title="生成最终答复",
                task_status="success",
                output_preview="已生成回复。",
            ),
        ]

        for item in cases:
            outputs.append(
                agent_observer.observe_multi_agent_task(
                    trace_id=trace_id,
                    parent_span_id=parent_span_id,
                    observation=item,
                )
            )

        return outputs

    def run_full_observability_flow(self) -> dict:
        trace = trace_collector.start_trace(
            tenant_id="tenant_001",
            user_id="user_001",
            agent_id="customer_service_agent",
        )

        trace_id = trace.trace_id
        root_span_id = trace.root_span_id

        self.observe_rag_demo(trace_id, root_span_id)
        self.observe_llm_demo(trace_id, root_span_id)
        self.observe_tool_demo(trace_id, root_span_id)
        self.observe_mcp_demo(trace_id, root_span_id)
        self.observe_multi_agent_demo(trace_id, root_span_id)

        final_answer = "根据退款规则和订单状态，订单 10001 未发货，可以申请退款。"

        trace_collector.finish_trace(
            trace_id=trace_id,
            status=TraceStatus.SUCCESS,
            final_answer=final_answer,
        )

        return {
            "trace": trace_collector.get_trace(trace_id),
            "tree": trace_collector.render_trace_tree(trace_id),
            "summary": self.build_trace_summary(trace_id),
            "metrics": metrics_registry.summary(),
        }

    def build_trace_summary(
        self,
        trace_id: str,
    ) -> dict:
        trace = trace_collector.traces[trace_id]

        total_latency_ms = int(
            (trace.updated_at - trace.created_at) * 1000
        )

        llm_calls = 0
        rag_calls = 0
        tool_calls = 0
        mcp_calls = 0
        total_tokens = 0
        total_cost = 0.0

        for span in trace.spans:
            if span.kind == SpanKind.LLM:
                llm_calls += 1
                usage = span.output.get("usage", {})
                total_tokens += (
                    usage.get("input_tokens", 0)
                    + usage.get("cached_input_tokens", 0)
                    + usage.get("output_tokens", 0)
                    + usage.get("reasoning_tokens", 0)
                )
                total_cost += usage.get("cost", 0.0)

            elif span.kind == SpanKind.RAG:
                rag_calls += 1

            elif span.kind == SpanKind.TOOL:
                tool_calls += 1

            elif span.kind == SpanKind.MCP:
                mcp_calls += 1

        summary = TraceSummary(
            trace_id=trace.trace_id,
            run_id=trace.run_id,
            agent_id=trace.agent_id,
            status=trace.status,
            total_latency_ms=total_latency_ms,
            span_count=len(trace.spans),
            llm_calls=llm_calls,
            rag_calls=rag_calls,
            tool_calls=tool_calls,
            mcp_calls=mcp_calls,
            total_tokens=total_tokens,
            total_cost=round(total_cost, 6),
        )

        return asdict(summary)

    def get_trace_tree(
        self,
        trace_id: str,
    ) -> str:
        return trace_collector.render_trace_tree(trace_id)

    def get_trace(
        self,
        trace_id: str,
    ) -> dict:
        return trace_collector.get_trace(trace_id)

    def list_traces(self) -> list[dict]:
        return trace_collector.list_traces()

    def list_metrics(self) -> list[dict]:
        return metrics_registry.list_points()

    def metrics_summary(self) -> dict:
        return metrics_registry.summary()


ai_observability_service = AIObservabilityService()