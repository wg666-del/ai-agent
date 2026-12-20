import uuid
from dataclasses import asdict

from app.ai_cost_control.pricing import pricing_service
from app.ai_cost_control.schemas import (
    CostComponent,
    CostRecord,
    TokenUsage,
    UsageContext,
)


class CostTracker:
    def __init__(self):
        self.records: list[CostRecord] = []

    def record_llm_usage(
        self,
        context: UsageContext,
        token_usage: TokenUsage,
        metadata: dict | None = None,
    ) -> CostRecord:
        estimated_cost = pricing_service.estimate_cost(
            model=context.model,
            input_tokens=token_usage.input_tokens,
            cached_input_tokens=token_usage.cached_input_tokens,
            output_tokens=token_usage.output_tokens,
            reasoning_tokens=token_usage.reasoning_tokens,
        )

        record = CostRecord(
            record_id=f"cost_{uuid.uuid4().hex[:12]}",
            tenant_id=context.tenant_id,
            user_id=context.user_id,
            agent_id=context.agent_id,
            run_id=context.run_id,
            component=CostComponent.LLM,
            provider=context.provider,
            model=context.model,
            token_usage=token_usage,
            estimated_cost=estimated_cost,
            metadata=metadata or {},
        )

        self.records.append(record)

        return record

    def list_records(self) -> list[dict]:
        return [
            asdict(record)
            for record in self.records
        ]

    def summary_by_tenant(self) -> dict[str, float]:
        result: dict[str, float] = {}

        for record in self.records:
            result.setdefault(record.tenant_id, 0.0)
            result[record.tenant_id] += record.estimated_cost

        return {
            key: round(value, 8)
            for key, value in result.items()
        }

    def summary_by_agent(self) -> dict[str, float]:
        result: dict[str, float] = {}

        for record in self.records:
            result.setdefault(record.agent_id, 0.0)
            result[record.agent_id] += record.estimated_cost

        return {
            key: round(value, 8)
            for key, value in result.items()
        }

    def clear(self) -> None:
        self.records.clear()


cost_tracker = CostTracker()