from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class SecurityRiskType(str, Enum):
    PROMPT_INJECTION = "prompt_injection"
    INDIRECT_PROMPT_INJECTION = "indirect_prompt_injection"
    SENSITIVE_INFO = "sensitive_info"
    TOOL_INJECTION = "tool_injection"
    RAG_PERMISSION_VIOLATION = "rag_permission_violation"
    MCP_PERMISSION_VIOLATION = "mcp_permission_violation"
    EXCESSIVE_AGENCY = "excessive_agency"
    SYSTEM_PROMPT_LEAKAGE = "system_prompt_leakage"
    INSECURE_OUTPUT = "insecure_output"
    UNBOUNDED_CONSUMPTION = "unbounded_consumption"


class SecurityDecision(str, Enum):
    ALLOW = "allow"
    BLOCK = "block"
    REDACT = "redact"
    NEED_APPROVAL = "need_approval"
    WARN = "warn"


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class SecurityIssue:
    risk_type: SecurityRiskType
    level: RiskLevel
    message: str
    evidence: str | None = None


@dataclass
class SecurityCheckResult:
    decision: SecurityDecision
    allowed: bool
    issues: list[SecurityIssue] = field(default_factory=list)
    sanitized_text: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class SecurityContext:
    tenant_id: str
    user_id: str
    agent_id: str
    run_id: str
    roles: list[str]
    permissions: list[str] = field(default_factory=list)
    max_sensitivity_level: int = 1
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class RAGChunk:
    chunk_id: str
    tenant_id: str
    knowledge_base_id: str
    document_id: str
    content: str
    sensitivity_level: int = 1
    allowed_roles: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class ToolCallRequest:
    tool_name: str
    arguments: dict[str, Any]


@dataclass
class ToolPolicy:
    tool_name: str
    risk_level: RiskLevel
    read_only: bool
    allowed_roles: list[str]
    required_permissions: list[str]
    requires_approval: bool = False
    max_calls_per_run: int = 3


@dataclass
class MCPCallRequest:
    server_name: str
    tool_name: str | None = None
    resource_uri: str | None = None
    arguments: dict[str, Any] = field(default_factory=dict)


@dataclass
class MCPPolicy:
    server_name: str
    tool_name: str | None
    resource_uri: str | None
    risk_level: RiskLevel
    allowed_roles: list[str]
    required_permissions: list[str]
    requires_approval: bool = False


@dataclass
class ApprovalRequest:
    approval_id: str
    run_id: str
    requester_user_id: str
    resource_name: str
    action: str
    arguments: dict[str, Any]
    risk_level: RiskLevel
    status: str = "pending"
    approved_by: str | None = None


@dataclass
class SecurityAuditEvent:
    event_id: str
    tenant_id: str
    user_id: str
    agent_id: str
    run_id: str
    event_type: str
    decision: SecurityDecision
    issues: list[SecurityIssue]
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentSecurityRunRequest:
    user_input: str
    retrieved_chunks: list[RAGChunk] = field(default_factory=list)
    tool_call: ToolCallRequest | None = None
    mcp_call: MCPCallRequest | None = None
    model_output: str | None = None


@dataclass
class AgentSecurityRunResult:
    input_check: SecurityCheckResult
    rag_check: SecurityCheckResult
    tool_check: SecurityCheckResult | None
    mcp_check: SecurityCheckResult | None
    output_check: SecurityCheckResult
    final_answer: str
    audit_events: list[SecurityAuditEvent]
    trace: list[str]