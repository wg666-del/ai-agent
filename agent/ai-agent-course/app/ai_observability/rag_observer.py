from dataclasses import asdict

from app.ai_observability.metrics import metrics_registry
from app.ai_observability.schemas import (
    RAGObservation,
    SpanKind,
    SpanStatus,
)
from app.ai_observability.trace_collector import trace_collector


class RAGObserver:
    def observe_retrieval(
        self,
        trace_id: str,
        parent_span_id: str | None,
        observation: RAGObservation,
    ) -> dict:
        span = trace_collector.start_span(
            trace_id=trace_id,
            name="rag.retrieve",
            kind=SpanKind.RAG,
            parent_span_id=parent_span_id,
            input={
                "query": observation.query,
                "rewritten_query": observation.rewritten_query,
                "knowledge_base_ids": observation.knowledge_base_ids,
                "top_k": observation.top_k,
            },
        )

        trace_collector.add_event(
            span_id=span.span_id,
            name="rag.vector_search.finished",
            data={
                "retrieved_chunk_ids": observation.retrieved_chunk_ids,
            },
        )

        if observation.filtered_chunk_ids:
            trace_collector.add_event(
                span_id=span.span_id,
                name="rag.permission_filter.finished",
                data={
                    "filtered_chunk_ids": observation.filtered_chunk_ids,
                },
            )

        trace_collector.finish_span(
            span_id=span.span_id,
            status=SpanStatus.SUCCESS,
            output=asdict(observation),
        )

        metrics_registry.record(
            name="rag.retrieval_count",
            value=1,
            tags={
                "kb": ",".join(observation.knowledge_base_ids),
            },
        )
        metrics_registry.record(
            name="rag.retrieved_chunks",
            value=len(observation.retrieved_chunk_ids),
        )
        metrics_registry.record(
            name="rag.filtered_chunks",
            value=len(observation.filtered_chunk_ids),
        )
        metrics_registry.record(
            name="rag.context_tokens",
            value=observation.context_tokens,
        )
        metrics_registry.record(
            name="rag.latency_ms",
            value=observation.latency_ms,
        )

        return asdict(span)


rag_observer = RAGObserver()