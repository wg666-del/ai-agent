from dataclasses import asdict

from app.ai_observability.metrics import metrics_registry
from app.ai_observability.schemas import (
    SpanKind,
    SpanStatus,
    ToolObservation,
)
from app.ai_observability.trace_collector import trace_collector


class ToolObserver:
    def observe_tool_call(
        self,
        trace_id: str,
        parent_span_id: str | None,
        observation: ToolObservation,
    ) -> dict:
        span = trace_collector.start_span(
            trace_id=trace_id,
            name=f"tool.call.{observation.tool_name}",
            kind=SpanKind.TOOL,
            parent_span_id=parent_span_id,
            input={
                "tool_name": observation.tool_name,
                "arguments": observation.arguments,
                "risk_level": observation.risk_level,
                "approved": observation.approved,
            },
        )

        trace_collector.add_event(
            span_id=span.span_id,
            name="tool.started",
            data={
                "tool_name": observation.tool_name,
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
            name="tool.call_count",
            value=1,
            tags={
                "tool_name": observation.tool_name,
                "success": str(observation.success),
            },
        )
        metrics_registry.record(
            name="tool.latency_ms",
            value=observation.latency_ms,
            tags={
                "tool_name": observation.tool_name,
            },
        )

        return asdict(span)


tool_observer = ToolObserver()