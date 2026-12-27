from dataclasses import asdict

from app.ai_observability.metrics import metrics_registry
from app.ai_observability.schemas import (
    MCPObservation,
    SpanKind,
    SpanStatus,
)
from app.ai_observability.trace_collector import trace_collector


class MCPObserver:
    def observe_mcp_call(
        self,
        trace_id: str,
        parent_span_id: str | None,
        observation: MCPObservation,
    ) -> dict:
        name = (
            f"mcp.call.{observation.server_name}.{observation.tool_name}"
            if observation.tool_name
            else f"mcp.resource.{observation.server_name}.{observation.resource_uri}"
        )

        span = trace_collector.start_span(
            trace_id=trace_id,
            name=name,
            kind=SpanKind.MCP,
            parent_span_id=parent_span_id,
            input={
                "server_name": observation.server_name,
                "tool_name": observation.tool_name,
                "resource_uri": observation.resource_uri,
                "transport": observation.transport,
                "risk_level": observation.risk_level,
                "approved": observation.approved,
            },
        )

        trace_collector.add_event(
            span_id=span.span_id,
            name="mcp.started",
            data={
                "server_name": observation.server_name,
            },
        )

        status = SpanStatus.SUCCESS if observation.success else SpanStatus.FAILED

        trace_collector.finish_span(
            span_id=span.span_id,
            status=status,
            output={
                "result_preview": observation.result_preview,
            },
            error_message=observation.error_message,
        )

        metrics_registry.record(
            name="mcp.call_count",
            value=1,
            tags={
                "server_name": observation.server_name,
                "success": str(observation.success),
            },
        )
        metrics_registry.record(
            name="mcp.latency_ms",
            value=observation.latency_ms,
            tags={
                "server_name": observation.server_name,
            },
        )

        return asdict(span)


mcp_observer = MCPObserver()