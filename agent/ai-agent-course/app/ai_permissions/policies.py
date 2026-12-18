from app.ai_permissions.schemas import (
    AgentAccessPolicy,
    KnowledgeBaseAccessPolicy,
    MCPAccessPolicy,
    RiskLevel,
    ToolAccessPolicy,
)


AGENT_POLICIES = [
    AgentAccessPolicy(
        agent_id="customer_service_agent",
        allowed_roles=["customer_service", "admin"],
    ),
    AgentAccessPolicy(
        agent_id="finance_agent",
        allowed_roles=["finance", "admin"],
    ),
    AgentAccessPolicy(
        agent_id="hr_agent",
        allowed_roles=["hr", "admin"],
    ),
]


KB_POLICIES = [
    KnowledgeBaseAccessPolicy(
        knowledge_base_id="kb_customer_service",
        allowed_roles=["customer_service", "admin"],
        max_sensitivity_level=2,
    ),
    KnowledgeBaseAccessPolicy(
        knowledge_base_id="kb_finance",
        allowed_roles=["finance", "admin"],
        max_sensitivity_level=4,
    ),
    KnowledgeBaseAccessPolicy(
        knowledge_base_id="kb_hr",
        allowed_roles=["hr", "admin"],
        max_sensitivity_level=4,
    ),
]


TOOL_POLICIES = [
    ToolAccessPolicy(
        tool_name="query_order",
        allowed_roles=["customer_service", "admin"],
        required_permissions=["tool.query_order.call"],
        risk_level=RiskLevel.LOW,
        read_only=True,
        requires_approval=False,
    ),
    ToolAccessPolicy(
        tool_name="refund_order",
        allowed_roles=["admin"],
        required_permissions=["tool.refund_order.call"],
        risk_level=RiskLevel.HIGH,
        read_only=False,
        requires_approval=True,
    ),
    ToolAccessPolicy(
        tool_name="send_email",
        allowed_roles=["admin", "manager"],
        required_permissions=["tool.send_email.call"],
        risk_level=RiskLevel.HIGH,
        read_only=False,
        requires_approval=True,
    ),
]


MCP_POLICIES = [
    MCPAccessPolicy(
        server_name="order-mcp-server",
        tool_name="query_order_status",
        resource_uri=None,
        allowed_roles=["customer_service", "admin"],
        required_permissions=["mcp.order.query_order_status.call"],
        risk_level=RiskLevel.LOW,
        requires_approval=False,
    ),
    MCPAccessPolicy(
        server_name="order-mcp-server",
        tool_name="refund_order",
        resource_uri=None,
        allowed_roles=["admin"],
        required_permissions=["mcp.order.refund_order.call"],
        risk_level=RiskLevel.HIGH,
        requires_approval=True,
    ),
    MCPAccessPolicy(
        server_name="kb-mcp-server",
        tool_name=None,
        resource_uri="policy://refund",
        allowed_roles=["customer_service", "admin"],
        required_permissions=["mcp.kb.policy_refund.read"],
        risk_level=RiskLevel.LOW,
        requires_approval=False,
    ),
]