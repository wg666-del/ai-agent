from dataclasses import dataclass, field
from enum import Enum
from time import time
from typing import Any


class OptimizationDecision(str, Enum):
    KEEP = "keep"
    TRIM = "trim"
    COMPRESS = "compress"
    CACHE_HIT = "cache_hit"
    CACHE_MISS = "cache_miss"
    PARALLEL = "parallel"
    ASYNC_TASK = "async_task"
    DEGRADED = "degraded"


class TaskComplexity(str, Enum):
    SIMPLE = "simple"
    NORMAL = "normal"
    COMPLEX = "complex"
    DEEP = "deep"


@dataclass
class TokenBudget:
    total_budget: int
    system_prompt_budget: int
    history_budget: int
    rag_budget: int
    tool_result_budget: int
    memory_budget: int
    output_reserved: int


@dataclass
class TokenBudgetUsage:
    system_prompt_tokens: int
    history_tokens: int
    rag_tokens: int
    tool_result_tokens: int
    memory_tokens: int
    output_reserved: int
    total_used: int
    over_budget: bool


@dataclass
class PromptOptimizeResult:
    original_prompt: str
    optimized_prompt: str
    original_tokens: int
    optimized_tokens: int
    saved_tokens: int
    decision: OptimizationDecision
    notes: list[str] = field(default_factory=list)


@dataclass
class ContextItem:
    item_id: str
    kind: str
    content: str
    priority: int = 1
    tokens: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class ContextOptimizeResult:
    kept_items: list[ContextItem]
    dropped_items: list[ContextItem]
    total_tokens: int
    budget: int
    decision: OptimizationDecision


@dataclass
class CacheEntry:
    key: str
    value: Any
    created_at: float = field(default_factory=time)
    ttl_seconds: int = 300
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class CacheResult:
    decision: OptimizationDecision
    key: str
    value: Any | None = None
    reason: str = ""


@dataclass
class RAGOptimizePlan:
    query: str
    need_query_rewrite: bool
    top_k: int
    rerank_top_n: int
    use_exact_match: bool
    use_cache: bool
    context_budget: int
    notes: list[str] = field(default_factory=list)


@dataclass
class ToolExecutionResult:
    tool_name: str
    success: bool
    latency_ms: int
    result: dict[str, Any]
    error_message: str | None = None


@dataclass
class StreamingEvent:
    event: str
    data: dict[str, Any]


@dataclass
class PerformanceMetric:
    name: str
    value: float
    tags: dict[str, str] = field(default_factory=dict)


@dataclass
class PerformanceRunResult:
    user_input: str
    complexity: TaskComplexity
    token_budget: TokenBudget
    prompt_result: PromptOptimizeResult
    context_result: ContextOptimizeResult
    rag_plan: RAGOptimizePlan
    tool_results: list[ToolExecutionResult]
    streaming_events: list[StreamingEvent]
    metrics: list[PerformanceMetric]
    final_answer: str
    trace: list[str]