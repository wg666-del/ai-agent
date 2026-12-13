from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class EnterpriseMCPIntent(str, Enum):
    QUERY_ORDER = "query_order"
    SEARCH_POLICY = "search_policy"
    QUERY_CUSTOMER = "query_customer"
    REFUND_ORDER = "refund_order"
    GENERAL = "general"


class EnterpriseMCPRunStatus(str, Enum):
    SUCCESS = "success"
    FAILED = "failed"
    WAITING_APPROVAL = "waiting_approval"
    NO_TOOL_NEEDED = "no_tool_needed"


class MCPRiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class EnterpriseMCPTool:
    server_name: str
    name: str
    description: str
    input_schema: dict[str, Any]
    risk_level: MCPRiskLevel = MCPRiskLevel.LOW
    read_only: bool = True
    required_roles: list[str] = field(default_factory=list)

    @property
    def full_name(self) -> str:
        return f"{self.server_name}.{self.name}"


@dataclass
class EnterpriseMCPResource:
    server_name: str
    uri: str
    title: str
    description: str
    mime_type: str = "text/markdown"
    required_roles: list[str] = field(default_factory=list)


@dataclass
class EnterpriseMCPPrompt:
    server_name: str
    name: str
    description: str
    arguments: list[str] = field(default_factory=list)


@dataclass
class EnterpriseMCPServer:
    server_name: str
    description: str
    tools: list[EnterpriseMCPTool]
    resources: list[EnterpriseMCPResource]
    prompts: list[EnterpriseMCPPrompt]
    enabled: bool = True


@dataclass
class EnterpriseMCPToolSelection:
    intent: EnterpriseMCPIntent
    tool_full_name: str | None
    arguments: dict[str, Any]
    reason: str
    confidence: float = 0.8


@dataclass
class EnterpriseMCPToolResult:
    server_name: str
    tool_name: str
    success: bool
    result: Any = None
    error_message: str | None = None
    risk_level: MCPRiskLevel = MCPRiskLevel.LOW
    confirmed: bool = False


@dataclass
class EnterpriseMCPApproval:
    approval_id: str
    tenant_id: str
    user_id: str
    role: str
    tool_full_name: str
    arguments: dict[str, Any]
    reason: str
    risk_level: MCPRiskLevel = MCPRiskLevel.HIGH
    status: str = "pending"


@dataclass
class EnterpriseMCPTrace:
    event: str
    message: str
    data: dict[str, Any] = field(default_factory=dict)


@dataclass
class EnterpriseMCPAgentRequest:
    user_request: str
    tenant_id: str = "tenant_001"
    user_id: str = "anonymous"
    role: str = "customer_service"
    confirmed_approval_id: str | None = None


@dataclass
class EnterpriseMCPAgentResult:
    status: EnterpriseMCPRunStatus
    user_request: str
    intent: EnterpriseMCPIntent
    selected_tool: EnterpriseMCPToolSelection | None
    tool_result: EnterpriseMCPToolResult | None
    final_answer: str
    approval: EnterpriseMCPApproval | None = None
    context: str | None = None
    traces: list[EnterpriseMCPTrace] = field(default_factory=list)