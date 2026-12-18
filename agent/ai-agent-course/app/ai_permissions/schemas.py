from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class SubjectType(str, Enum):
    USER = "user"
    ROLE = "role"
    DEPARTMENT = "department"


class ResourceType(str, Enum):
    AGENT = "agent"
    KNOWLEDGE_BASE = "knowledge_base"
    DOCUMENT = "document"
    CHUNK = "chunk"
    TOOL = "tool"
    MCP_SERVER = "mcp_server"
    MCP_TOOL = "mcp_tool"
    MCP_RESOURCE = "mcp_resource"
    MEMORY = "memory"


class PermissionDecision(str, Enum):
    ALLOW = "allow"
    DENY = "deny"
    NEED_APPROVAL = "need_approval"


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class UserContext:
    tenant_id: str
    user_id: str
    roles: list[str]
    departments: list[str] = field(default_factory=list)
    permissions: list[str] = field(default_factory=list)
    max_sensitivity_level: int = 1


@dataclass
class ResourceRef:
    resource_type: ResourceType
    resource_id: str
    tenant_id: str
    owner_user_id: str | None = None
    department_id: str | None = None
    sensitivity_level: int = 1
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class PermissionCheckRequest:
    context: UserContext
    resource: ResourceRef
    action: str
    arguments: dict[str, Any] = field(default_factory=dict)


@dataclass
class PermissionCheckResult:
    decision: PermissionDecision
    allowed: bool
    reason: str
    required_approval: bool = False
    matched_policy: str | None = None


@dataclass
class AgentAccessPolicy:
    agent_id: str
    allowed_roles: list[str]
    allowed_users: list[str] = field(default_factory=list)
    allowed_departments: list[str] = field(default_factory=list)


@dataclass
class KnowledgeBaseAccessPolicy:
    knowledge_base_id: str
    allowed_roles: list[str]
    allowed_users: list[str] = field(default_factory=list)
    allowed_departments: list[str] = field(default_factory=list)
    max_sensitivity_level: int = 1


@dataclass
class ToolAccessPolicy:
    tool_name: str
    allowed_roles: list[str]
    required_permissions: list[str]
    risk_level: RiskLevel = RiskLevel.LOW
    read_only: bool = True
    requires_approval: bool = False


@dataclass
class MCPAccessPolicy:
    server_name: str
    tool_name: str | None
    resource_uri: str | None
    allowed_roles: list[str]
    required_permissions: list[str]
    risk_level: RiskLevel = RiskLevel.LOW
    requires_approval: bool = False


@dataclass
class ApprovalRequest:
    approval_id: str
    tenant_id: str
    requester_user_id: str
    resource_type: ResourceType
    resource_id: str
    action: str
    arguments: dict[str, Any]
    risk_level: RiskLevel
    status: str = "pending"
    approved_by: str | None = None


@dataclass
class AuditEvent:
    event_id: str
    tenant_id: str
    user_id: str
    resource_type: ResourceType
    resource_id: str
    action: str
    decision: PermissionDecision
    reason: str
    metadata: dict[str, Any] = field(default_factory=dict)