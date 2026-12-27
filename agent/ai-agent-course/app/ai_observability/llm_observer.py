from dataclasses import asdict

from app.ai_observability.metrics import metrics_registry
from app.ai_observability.schemas import (
    LLMObservation,
    SpanKind,
    SpanStatus,
)
from app.ai_observability.trace_collector import trace_collector


class LLMObserver:
    def observe_llm_call(
        self,
        trace_id: str,
        parent_span_id: str | None,
        observation: LLMObservation,
        prompt_preview: str,
        response_preview: str,
    ) -> dict:
        span = trace_collector.start_span(
            trace_id=trace_id,
            name="llm.call",
            kind=SpanKind.LLM,
            parent_span_id=parent_span_id,
            input={
                "provider": observation.provider,
                "model": observation.model,
                "prompt_version": observation.prompt_version,
                "prompt_preview": prompt_preview[:300],
            },
            metadata={
                "model": observation.model,
            },
        )

        trace_collector.add_event(
            span_id=span.span_id,
            name="llm.request.started",
            data={
                "model": observation.model,
            },
        )

        trace_collector.finish_span(
            span_id=span.span_id,
            status=SpanStatus.SUCCESS,
            output={
                "response_preview": response_preview[:300],
                "usage": asdict(observation),
            },
        )

        metrics_registry.record(
            name="llm.input_tokens",
            value=observation.input_tokens,
            tags={
                "model": observation.model,
            },
        )
        metrics_registry.record(
            name="llm.output_tokens",
            value=observation.output_tokens,
            tags={
                "model": observation.model,
            },
        )
        metrics_registry.record(
            name="llm.cost",
            value=observation.cost,
            tags={
                "model": observation.model,
            },
        )
        metrics_registry.record(
            name="llm.latency_ms",
            value=observation.latency_ms,
            tags={
                "model": observation.model,
            },
        )

        return asdict(span)


llm_observer = LLMObserver()