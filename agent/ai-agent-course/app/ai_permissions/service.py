from dataclasses import asdict

from app.ai_permissions.approval import approval_service
from app.ai_permissions.audit import audit_logger
from app.ai_permissions.mcp_guard import MCPPermissionGuard
from app.ai_permissions.permission_engine import PermissionEngine
from app.ai_permissions.rag_guard import RAGPermissionGuard
from app.ai_permissions.schemas import (
    PermissionCheckRequest,
    ResourceRef,
    ResourceType,
    RiskLevel,
    UserContext,
)
from app.ai_permissions.tool_guard import ToolPermissionGuard


class AIPermissionService:
    def __init__(self):
        self.engine = PermissionEngine()
        self.rag_guard = RAGPermissionGuard()
        self.tool_guard = ToolPermissionGuard()
        self.mcp_guard = MCPPermissionGuard()

    def demo_context(
        self,
        role: str = "customer_service",
    ) -> UserContext:
        if role == "admin":
            return UserContext(
                tenant_id="tenant_001",
                user_id="admin_001",
                roles=["admin"],
                departments=["service", "finance", "hr"],
                permissions=[
                    "agent:*:use",
                    "tool.query_order.call",
                    "tool.refund_order.call",
                    "tool.send_email.call",
                    "mcp.order.query_order_status.call",
                    "mcp.order.refund_order.call",
                    "mcp.kb.policy_refund.read",
                ],
                max_sensitivity_level=5,
            )

        if role == "finance":
            return UserContext(
                tenant_id="tenant_001",
                user_id="finance_001",
                roles=["finance"],
                departments=["finance"],
                permissions=[
                    "agent:finance_agent:use",
                    "knowledge_base:kb_finance:read",
                ],
                max_sensitivity_level=4,
            )

        return UserContext(
            tenant_id="tenant_001",
            user_id="cs_001",
            roles=["customer_service"],
            departments=["service"],
            permissions=[
                "agent:customer_service_agent:use",
                "knowledge_base:kb_customer_service:read",
                "tool.query_order.call",
                "mcp.order.query_order_status.call",
                "mcp.kb.policy_refund.read",
            ],
            max_sensitivity_level=2,
        )

    def check_agent_access(
        self,
        context: UserContext,
        agent_id: str,
    ) -> dict:
        resource = ResourceRef(
            resource_type=ResourceType.AGENT,
            resource_id=agent_id,
            tenant_id=context.tenant_id,
        )

        result = self.engine.check(
            PermissionCheckRequest(
                context=context,
                resource=resource,
                action="use",
            )
        )

        audit_logger.record(
            context=context,
            resource=resource,
            action="use",
            decision=result.decision,
            reason=result.reason,
        )

        return asdict(result)

    def filter_rag_chunks(
        self,
        context: UserContext,
        chunks: list[dict],
    ) -> list[dict]:
        return self.rag_guard.filter_chunks(
            context=context,
            chunks=chunks,
        )

    def check_tool_call(
        self,
        context: UserContext,
        tool_name: str,
        arguments: dict,
    ) -> dict:
        result = self.tool_guard.check_tool_call(
            context=context,
            tool_name=tool_name,
            arguments=arguments,
        )

        resource = ResourceRef(
            resource_type=ResourceType.TOOL,
            resource_id=tool_name,
            tenant_id=context.tenant_id,
        )

        audit_logger.record(
            context=context,
            resource=resource,
            action="call",
            decision=result.decision,
            reason=result.reason,
            metadata={
                "arguments": arguments,
            },
        )

        if result.required_approval:
            approval = approval_service.create_approval(
                tenant_id=context.tenant_id,
                requester_user_id=context.user_id,
                resource_type=ResourceType.TOOL,
                resource_id=tool_name,
                action="call",
                arguments=arguments,
                risk_level=RiskLevel.HIGH,
            )

            data = asdict(result)
            data["approval"] = asdict(approval)
            return data

        return asdict(result)

    def check_mcp_tool_call(
        self,
        context: UserContext,
        server_name: str,
        tool_name: str,
        arguments: dict,
    ) -> dict:
        result = self.mcp_guard.check_mcp_tool_call(
            context=context,
            server_name=server_name,
            tool_name=tool_name,
            arguments=arguments,
        )

        resource = ResourceRef(
            resource_type=ResourceType.MCP_TOOL,
            resource_id=f"{server_name}.{tool_name}",
            tenant_id=context.tenant_id,
        )

        audit_logger.record(
            context=context,
            resource=resource,
            action="call",
            decision=result.decision,
            reason=result.reason,
            metadata={
                "arguments": arguments,
            },
        )

        if result.required_approval:
            approval = approval_service.create_approval(
                tenant_id=context.tenant_id,
                requester_user_id=context.user_id,
                resource_type=ResourceType.MCP_TOOL,
                resource_id=f"{server_name}.{tool_name}",
                action="call",
                arguments=arguments,
                risk_level=RiskLevel.HIGH,
            )

            data = asdict(result)
            data["approval"] = asdict(approval)
            return data

        return asdict(result)

    def check_mcp_resource_read(
        self,
        context: UserContext,
        server_name: str,
        resource_uri: str,
    ) -> dict:
        result = self.mcp_guard.check_mcp_resource_read(
            context=context,
            server_name=server_name,
            resource_uri=resource_uri,
        )

        resource = ResourceRef(
            resource_type=ResourceType.MCP_RESOURCE,
            resource_id=f"{server_name}.{resource_uri}",
            tenant_id=context.tenant_id,
        )

        audit_logger.record(
            context=context,
            resource=resource,
            action="read",
            decision=result.decision,
            reason=result.reason,
        )

        return asdict(result)

    def approve(
        self,
        approval_id: str,
        approved_by: str,
    ) -> dict:
        return asdict(
            approval_service.approve(
                approval_id=approval_id,
                approved_by=approved_by,
            )
        )

    def list_approvals(self) -> list[dict]:
        return [
            asdict(item)
            for item in approval_service.list_all()
        ]

    def list_audit_events(self) -> list[dict]:
        return audit_logger.list_events()


ai_permission_service = AIPermissionService()