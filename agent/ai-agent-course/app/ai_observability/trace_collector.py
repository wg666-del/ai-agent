import uuid
from dataclasses import asdict
from time import time

from app.ai_observability.schemas import (
    ObservabilitySpan,
    ObservabilityTrace,
    SpanKind,
    SpanStatus,
    TraceEvent,
    TraceStatus,
)


class TraceCollector:
    def __init__(self):
        self.traces: dict[str, ObservabilityTrace] = {}
        self.spans: dict[str, ObservabilitySpan] = {}

    def start_trace(
        self,
        tenant_id: str,
        user_id: str,
        agent_id: str,
        run_id: str | None = None,
    ) -> ObservabilityTrace:
        trace_id = f"trace_{uuid.uuid4().hex[:12]}"
        run_id = run_id or f"run_{uuid.uuid4().hex[:12]}"

        trace = ObservabilityTrace(
            trace_id=trace_id,
            run_id=run_id,
            tenant_id=tenant_id,
            user_id=user_id,
            agent_id=agent_id,
        )

        self.traces[trace_id] = trace

        root_span = self.start_span(
            trace_id=trace_id,
            name="agent.run",
            kind=SpanKind.AGENT_RUN,
            parent_span_id=None,
            input={
                "tenant_id": tenant_id,
                "user_id": user_id,
                "agent_id": agent_id,
            },
        )

        trace.root_span_id = root_span.span_id

        return trace

    def finish_trace(
        self,
        trace_id: str,
        status: TraceStatus,
        final_answer: str | None = None,
        error_message: str | None = None,
    ) -> ObservabilityTrace:
        trace = self._get_trace(trace_id)
        trace.status = status
        trace.final_answer = final_answer
        trace.error_message = error_message
        trace.updated_at = time()

        if trace.root_span_id:
            self.finish_span(
                span_id=trace.root_span_id,
                status=SpanStatus.SUCCESS
                if status == TraceStatus.SUCCESS
                else SpanStatus.FAILED,
                output={
                    "final_answer_preview": (final_answer or "")[:200],
                },
                error_message=error_message,
            )

        return trace

    def start_span(
        self,
        trace_id: str,
        name: str,
        kind: SpanKind,
        parent_span_id: str | None = None,
        input: dict | None = None,
        metadata: dict | None = None,
    ) -> ObservabilitySpan:
        trace = self._get_trace(trace_id)

        span = ObservabilitySpan(
            span_id=f"span_{uuid.uuid4().hex[:12]}",
            trace_id=trace_id,
            name=name,
            kind=kind,
            parent_span_id=parent_span_id or trace.root_span_id,
            input=input or {},
            metadata=metadata or {},
        )

        self.spans[span.span_id] = span
        trace.spans.append(span)
        trace.updated_at = time()

        return span

    def finish_span(
        self,
        span_id: str,
        status: SpanStatus,
        output: dict | None = None,
        error_message: str | None = None,
    ) -> ObservabilitySpan:
        span = self._get_span(span_id)
        span.status = status
        span.end_time = time()
        span.duration_ms = int(
            (span.end_time - span.start_time) * 1000
        )
        span.output = output or {}
        span.error_message = error_message

        trace = self._get_trace(span.trace_id)
        trace.updated_at = time()

        return span

    def add_event(
        self,
        span_id: str,
        name: str,
        data: dict | None = None,
    ) -> TraceEvent:
        span = self._get_span(span_id)

        event = TraceEvent(
            name=name,
            timestamp=time(),
            data=data or {},
        )

        span.events.append(event)

        return event

    def get_trace(
        self,
        trace_id: str,
    ) -> dict:
        trace = self._get_trace(trace_id)
        return asdict(trace)

    def list_traces(self) -> list[dict]:
        return [
            asdict(trace)
            for trace in self.traces.values()
        ]

    def render_trace_tree(
        self,
        trace_id: str,
    ) -> str:
        trace = self._get_trace(trace_id)

        children: dict[str | None, list[ObservabilitySpan]] = {}

        for span in trace.spans:
            children.setdefault(span.parent_span_id, []).append(span)

        lines = [
            f"Trace {trace.trace_id}｜run_id={trace.run_id}｜status={trace.status.value}",
            "",
        ]

        root_id = trace.root_span_id

        def walk(parent_id: str | None, depth: int):
            for span in children.get(parent_id, []):
                prefix = "  " * depth + "├── "
                duration = (
                    f"{span.duration_ms}ms"
                    if span.duration_ms is not None
                    else "running"
                )
                lines.append(
                    f"{prefix}{span.name} [{span.kind.value}] {span.status.value} {duration}"
                )

                for event in span.events:
                    lines.append(
                        f"{'  ' * (depth + 1)}└─ event: {event.name} {event.data}"
                    )

                walk(span.span_id, depth + 1)

        walk(None, 0)

        # 有些 span 的 parent 是 root_span_id，root_span 已经在 None 下展示；
        # walk 会递归展示子节点。
        return "\n".join(lines)

    def _get_trace(
        self,
        trace_id: str,
    ) -> ObservabilityTrace:
        if trace_id not in self.traces:
            raise ValueError(f"Trace 不存在：{trace_id}")

        return self.traces[trace_id]

    def _get_span(
        self,
        span_id: str,
    ) -> ObservabilitySpan:
        if span_id not in self.spans:
            raise ValueError(f"Span 不存在：{span_id}")

        return self.spans[span_id]


trace_collector = TraceCollector()