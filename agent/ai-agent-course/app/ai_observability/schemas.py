from dataclasses import dataclass, field
from enum import Enum
from time import time
from typing import Any


class TraceStatus(str, Enum):
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"


class SpanKind(str, Enum):
    AGENT_RUN = "agent_run"
    LLM = "llm"
    RAG = "rag"
    TOOL = "tool"
    MCP = "mcp"
    MEMORY = "memory"
    PERMISSION = "permission"
    SECURITY = "security"
    COST = "cost"
    MULTI_AGENT = "multi_agent"
    CUSTOM = "custom"


class SpanStatus(str, Enum):
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"


@dataclass
class TraceEvent:
    name: str
    timestamp: float
    data: dict[str, Any] = field(default_factory=dict)


@dataclass
class ObservabilitySpan:
    span_id: str
    trace_id: str
    name: str
    kind: SpanKind
    parent_span_id: str | None = None
    status: SpanStatus = SpanStatus.RUNNING
    start_time: float = field(default_factory=time)
    end_time: float | None = None
    duration_ms: int | None = None
    input: dict[str, Any] = field(default_factory=dict)
    output: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)
    events: list[TraceEvent] = field(default_factory=list)
    error_message: str | None = None


@dataclass
class ObservabilityTrace:
    trace_id: str
    run_id: str
    tenant_id: str
    user_id: str
    agent_id: str
    status: TraceStatus = TraceStatus.RUNNING
    root_span_id: str | None = None
    spans: list[ObservabilitySpan] = field(default_factory=list)
    final_answer: str | None = None
    error_message: str | None = None
    created_at: float = field(default_factory=time)
    updated_at: float = field(default_factory=time)


@dataclass
class LLMObservation:
    provider: str
    model: str
    prompt_version: str
    input_tokens: int
    output_tokens: int
    cached_input_tokens: int = 0
    reasoning_tokens: int = 0
    cost: float = 0.0
    latency_ms: int = 0
    stop_reason: str | None = None


@dataclass
class RAGObservation:
    query: str
    rewritten_query: str | None
    knowledge_base_ids: list[str]
    top_k: int
    retrieved_chunk_ids: list[str]
    filtered_chunk_ids: list[str]
    rerank_scores: dict[str, float] = field(default_factory=dict)
    context_tokens: int = 0
    latency_ms: int = 0


@dataclass
class ToolObservation:
    tool_name: str
    arguments: dict[str, Any]
    success: bool
    latency_ms: int
    result_preview: str | None = None
    risk_level: str = "low"
    approved: bool = False
    error_message: str | None = None


@dataclass
class MCPObservation:
    server_name: str
    tool_name: str | None
    resource_uri: str | None
    transport: str
    success: bool
    latency_ms: int
    result_preview: str | None = None
    risk_level: str = "low"
    approved: bool = False
    error_message: str | None = None


@dataclass
class MultiAgentObservation:
    supervisor_agent: str
    worker_agent: str
    task_id: str
    task_title: str
    task_status: str
    retry_count: int = 0
    handoff_from: str | None = None
    handoff_to: str | None = None
    output_preview: str | None = None


@dataclass
class MetricPoint:
    name: str
    value: float
    tags: dict[str, str] = field(default_factory=dict)
    timestamp: float = field(default_factory=time)


@dataclass
class TraceSummary:
    trace_id: str
    run_id: str
    agent_id: str
    status: TraceStatus
    total_latency_ms: int
    span_count: int
    llm_calls: int
    rag_calls: int
    tool_calls: int
    mcp_calls: int
    total_tokens: int
    total_cost: float