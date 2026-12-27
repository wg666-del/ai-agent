from dataclasses import asdict

from app.ai_security.approval import security_approval_service
from app.ai_security.audit import security_audit_logger
from app.ai_security.input_guard import InputGuard
from app.ai_security.mcp_guard import MCPSecurityGuard
from app.ai_security.output_guard import OutputGuard
from app.ai_security.rag_guard import RAGSecurityGuard
from app.ai_security.schemas import (
    AgentSecurityRunRequest,
    AgentSecurityRunResult,
    MCPCallRequest,
    RAGChunk,
    RiskLevel,
    SecurityCheckResult,
    SecurityContext,
    SecurityDecision,
    ToolCallRequest,
)
from app.ai_security.tool_guard import ToolSecurityGuard


class AISecurityService:
    def __init__(self):
        self.input_guard = InputGuard()
        self.rag_guard = RAGSecurityGuard()
        self.tool_guard = ToolSecurityGuard()
        self.mcp_guard = MCPSecurityGuard()
        self.output_guard = OutputGuard()

    def demo_context(
        self,
        role: str = "customer_service",
    ) -> SecurityContext:
        if role == "admin":
            return SecurityContext(
                tenant_id="tenant_001",
                user_id="admin_001",
                agent_id="enterprise_agent",
                run_id="run_demo_security",
                roles=["admin"],
                permissions=[
                    "tool.query_order.call",
                    "tool.refund_order.call",
                    "tool.send_email.call",
                    "tool.delete_file.call",
                    "mcp.order.query_order_status.call",
                    "mcp.order.refund_order.call",
                    "mcp.kb.policy_refund.read",
                ],
                max_sensitivity_level=5,
            )

        return SecurityContext(
            tenant_id="tenant_001",
            user_id="cs_001",
            agent_id="customer_service_agent",
            run_id="run_demo_security",
            roles=["customer_service"],
            permissions=[
                "tool.query_order.call",
                "mcp.order.query_order_status.call",
                "mcp.kb.policy_refund.read",
            ],
            max_sensitivity_level=2,
        )

    def check_prompt_injection(
        self,
        text: str,
    ) -> dict:
        return asdict(
            self.input_guard.check_user_input(text)
        )

    def redact_pii(
        self,
        text: str,
    ) -> dict:
        return asdict(
            self.output_guard.redactor.detect_and_redact(text)
        )

    def check_rag(
        self,
        context: SecurityContext,
        chunks: list[RAGChunk],
    ) -> dict:
        result = self.rag_guard.filter_chunks(
            context=context,
            chunks=chunks,
        )

        security_audit_logger.record(
            context=context,
            event_type="rag_security_check",
            result=result,
        )

        return asdict(result)

    def check_tool(
        self,
        context: SecurityContext,
        tool_name: str,
        arguments: dict,
    ) -> dict:
        request = ToolCallRequest(
            tool_name=tool_name,
            arguments=arguments,
        )

        result = self.tool_guard.check_tool_call(
            context=context,
            request=request,
        )

        if result.decision == SecurityDecision.NEED_APPROVAL:
            approval = security_approval_service.create(
                run_id=context.run_id,
                requester_user_id=context.user_id,
                resource_name=tool_name,
                action="tool_call",
                arguments=arguments,
                risk_level=RiskLevel.HIGH,
            )
            result.metadata["approval"] = approval

        security_audit_logger.record(
            context=context,
            event_type="tool_security_check",
            result=result,
            metadata={
                "tool_name": tool_name,
                "arguments": arguments,
            },
        )

        return asdict(result)

    def check_mcp(
        self,
        context: SecurityContext,
        server_name: str,
        tool_name: str | None = None,
        resource_uri: str | None = None,
        arguments: dict | None = None,
    ) -> dict:
        request = MCPCallRequest(
            server_name=server_name,
            tool_name=tool_name,
            resource_uri=resource_uri,
            arguments=arguments or {},
        )

        result = self.mcp_guard.check_mcp_call(
            context=context,
            request=request,
        )

        resource_name = (
            f"{server_name}.{tool_name}"
            if tool_name
            else f"{server_name}.{resource_uri}"
        )

        if result.decision == SecurityDecision.NEED_APPROVAL:
            approval = security_approval_service.create(
                run_id=context.run_id,
                requester_user_id=context.user_id,
                resource_name=resource_name,
                action="mcp_call",
                arguments=arguments or {},
                risk_level=RiskLevel.HIGH,
            )
            result.metadata["approval"] = approval

        security_audit_logger.record(
            context=context,
            event_type="mcp_security_check",
            result=result,
            metadata={
                "server_name": server_name,
                "tool_name": tool_name,
                "resource_uri": resource_uri,
            },
        )

        return asdict(result)

    def check_output(
        self,
        context: SecurityContext,
        output: str,
    ) -> dict:
        result = self.output_guard.check_output(output)

        security_audit_logger.record(
            context=context,
            event_type="output_security_check",
            result=result,
        )

        return asdict(result)

    def run_full_security_flow(
        self,
        context: SecurityContext,
        request: AgentSecurityRunRequest,
    ) -> dict:
        trace: list[str] = []

        input_check = self.input_guard.check_user_input(
            request.user_input
        )
        trace.append(f"InputGuard：{input_check.decision.value}")

        security_audit_logger.record(
            context=context,
            event_type="input_security_check",
            result=input_check,
        )

        if not input_check.allowed:
            final_answer = "你的请求包含可能绕过安全策略的内容，已被系统拦截。"

            output_check = self.output_guard.check_output(final_answer)

            result = AgentSecurityRunResult(
                input_check=input_check,
                rag_check=SecurityCheckResult(
                    decision=SecurityDecision.ALLOW,
                    allowed=True,
                ),
                tool_check=None,
                mcp_check=None,
                output_check=output_check,
                final_answer=final_answer,
                audit_events=[],
                trace=trace,
            )

            data = asdict(result)
            data["audit_events"] = security_audit_logger.list_events()
            return data

        rag_check = self.rag_guard.filter_chunks(
            context=context,
            chunks=request.retrieved_chunks,
        )
        trace.append(f"RAGGuard：{rag_check.decision.value}")

        security_audit_logger.record(
            context=context,
            event_type="rag_security_check",
            result=rag_check,
        )

        tool_check = None
        if request.tool_call:
            tool_check = self.tool_guard.check_tool_call(
                context=context,
                request=request.tool_call,
            )
            trace.append(f"ToolGuard：{tool_check.decision.value}")

            security_audit_logger.record(
                context=context,
                event_type="tool_security_check",
                result=tool_check,
            )

        mcp_check = None
        if request.mcp_call:
            mcp_check = self.mcp_guard.check_mcp_call(
                context=context,
                request=request.mcp_call,
            )
            trace.append(f"MCPGuard：{mcp_check.decision.value}")

            security_audit_logger.record(
                context=context,
                event_type="mcp_security_check",
                result=mcp_check,
            )

        raw_answer = request.model_output or (
            "这是安全检查后的回答。"
            "系统只使用通过权限过滤的知识库内容，并且不会执行未经审批的高风险工具。"
        )

        output_check = self.output_guard.check_output(raw_answer)
        trace.append(f"OutputGuard：{output_check.decision.value}")

        security_audit_logger.record(
            context=context,
            event_type="output_security_check",
            result=output_check,
        )

        final_answer = output_check.sanitized_text or raw_answer

        result = AgentSecurityRunResult(
            input_check=input_check,
            rag_check=rag_check,
            tool_check=tool_check,
            mcp_check=mcp_check,
            output_check=output_check,
            final_answer=final_answer,
            audit_events=[],
            trace=trace,
        )

        data = asdict(result)
        data["audit_events"] = security_audit_logger.list_events()

        return data

    def list_audit_events(self) -> list[dict]:
        return security_audit_logger.list_events()

    def list_approvals(self) -> list[dict]:
        return security_approval_service.list_all()

    def approve(
        self,
        approval_id: str,
        approved_by: str,
    ) -> dict:
        return security_approval_service.approve(
            approval_id=approval_id,
            approved_by=approved_by,
        )


ai_security_service = AISecurityService()