from dataclasses import asdict

from app.ai_observability.metrics import metrics_registry
from app.ai_observability.schemas import (
    MultiAgentObservation,
    SpanKind,
    SpanStatus,
)
from app.ai_observability.trace_collector import trace_collector


class AgentObserver:
    def observe_multi_agent_task(
        self,
        trace_id: str,
        parent_span_id: str | None,
        observation: MultiAgentObservation,
    ) -> dict:
        span = trace_collector.start_span(
            trace_id=trace_id,
            name=f"multi_agent.task.{observation.worker_agent}",
            kind=SpanKind.MULTI_AGENT,
            parent_span_id=parent_span_id,
            input={
                "supervisor_agent": observation.supervisor_agent,
                "worker_agent": observation.worker_agent,
                "task_id": observation.task_id,
                "task_title": observation.task_title,
                "handoff_from": observation.handoff_from,
                "handoff_to": observation.handoff_to,
            },
        )

        trace_collector.add_event(
            span_id=span.span_id,
            name="worker.task.started",
            data={
                "worker_agent": observation.worker_agent,
                "task_id": observation.task_id,
            },
        )

        status = (
            SpanStatus.SUCCESS
            if observation.task_status == "success"
            else SpanStatus.FAILED
        )

        trace_collector.finish_span(
            span_id=span.span_id,
            status=status,
            output={
                "task_status": observation.task_status,
                "retry_count": observation.retry_count,
                "output_preview": observation.output_preview,
            },
        )

        metrics_registry.record(
            name="multi_agent.task_count",
            value=1,
            tags={
                "worker_agent": observation.worker_agent,
                "status": observation.task_status,
            },
        )
        metrics_registry.record(
            name="multi_agent.retry_count",
            value=observation.retry_count,
            tags={
                "worker_agent": observation.worker_agent,
            },
        )

        return asdict(span)


agent_observer = AgentObserver()