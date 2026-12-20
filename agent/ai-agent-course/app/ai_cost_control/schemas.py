from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class CostComponent(str, Enum):
    LLM = "llm"
    EMBEDDING = "embedding"
    RERANK = "rerank"
    RAG = "rag"
    TOOL = "tool"
    MCP = "mcp"
    WEB_SEARCH = "web_search"
    FILE_PARSE = "file_parse"


class LimitScope(str, Enum):
    USER = "user"
    TENANT = "tenant"
    AGENT = "agent"
    MODEL = "model"
    TOOL = "tool"
    MCP_SERVER = "mcp_server"
    IP = "ip"
    GLOBAL = "global"


class LimitDecision(str, Enum):
    ALLOW = "allow"
    DENY = "deny"
    DEGRADED = "degraded"


@dataclass
class UsageContext:
    tenant_id: str
    user_id: str
    agent_id: str
    run_id: str
    model: str = "demo-fast-model"
    provider: str = "demo-provider"
    ip: str = "127.0.0.1"
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class TokenUsage:
    input_tokens: int = 0
    cached_input_tokens: int = 0
    output_tokens: int = 0
    reasoning_tokens: int = 0

    @property
    def total_tokens(self) -> int:
        return (
            self.input_tokens
            + self.cached_input_tokens
            + self.output_tokens
            + self.reasoning_tokens
        )


@dataclass
class ModelPrice:
    provider: str
    model: str
    input_price_per_1m: float
    cached_input_price_per_1m: float
    output_price_per_1m: float
    reasoning_price_per_1m: float = 0.0


@dataclass
class CostRecord:
    record_id: str
    tenant_id: str
    user_id: str
    agent_id: str
    run_id: str
    component: CostComponent
    provider: str
    model: str
    token_usage: TokenUsage
    estimated_cost: float
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class RateLimitRule:
    rule_id: str
    scope: LimitScope
    limit_key: str
    max_requests: int
    window_seconds: int
    description: str = ""


@dataclass
class RateLimitResult:
    decision: LimitDecision
    allowed: bool
    reason: str
    remaining: int
    reset_after_seconds: int


@dataclass
class QuotaRule:
    quota_id: str
    scope: LimitScope
    limit_key: str
    daily_token_limit: int
    daily_cost_limit: float
    monthly_cost_limit: float


@dataclass
class QuotaUsage:
    tokens_used_today: int = 0
    cost_used_today: float = 0.0
    cost_used_month: float = 0.0


@dataclass
class QuotaCheckResult:
    decision: LimitDecision
    allowed: bool
    reason: str
    usage: QuotaUsage
    estimated_new_cost: float


@dataclass
class AgentRunCostPlan:
    user_input: str
    estimated_input_tokens: int
    estimated_output_tokens: int
    max_tool_calls: int
    max_rag_chunks: int
    selected_model: str
    degraded: bool = False
    warnings: list[str] = field(default_factory=list)


@dataclass
class CostControlRunResult:
    context: UsageContext
    plan: AgentRunCostPlan
    rate_limit: RateLimitResult
    quota_check: QuotaCheckResult
    cost_record: CostRecord | None
    final_answer: str
    trace: list[str] = field(default_factory=list)