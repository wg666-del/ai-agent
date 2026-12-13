from app.enterprise_mcp_agent.context_builder import EnterpriseMCPContextBuilder
from app.enterprise_mcp_agent.gateway import enterprise_mcp_gateway
from app.enterprise_mcp_agent.intent_router import EnterpriseMCPIntentRouter
from app.enterprise_mcp_agent.schemas import (
    EnterpriseMCPAgentRequest,
    EnterpriseMCPAgentResult,
    EnterpriseMCPIntent,
    EnterpriseMCPRunStatus,
    EnterpriseMCPTrace,
    MCPRiskLevel,
)


class EnterpriseMCPAgent:
    def __init__(self):
        self.gateway = enterprise_mcp_gateway
        self.router = EnterpriseMCPIntentRouter()
        self.context_builder = EnterpriseMCPContextBuilder()

    def run(
        self,
        request: EnterpriseMCPAgentRequest,
    ) -> EnterpriseMCPAgentResult:
        traces: list[EnterpriseMCPTrace] = []

        self._trace(
            traces,
            "request_received",
            f"收到用户请求：{request.user_request}",
            {
                "tenant_id": request.tenant_id,
                "user_id": request.user_id,
                "role": request.role,
            },
        )

        tools = self.gateway.list_tools(
            role=request.role
        )

        self._trace(
            traces,
            "tools_discovered",
            f"发现可用 MCP 工具数量：{len(tools)}",
            {
                "tools": [tool.full_name for tool in tools],
            },
        )

        selection = self.router.route(
            user_request=request.user_request,
            available_tools=tools,
        )

        self._trace(
            traces,
            "tool_selected",
            f"工具选择：{selection.tool_full_name}",
            {
                "intent": selection.intent.value,
                "arguments": selection.arguments,
                "reason": selection.reason,
            },
        )

        if not selection.tool_full_name:
            final_answer = self.context_builder.build_final_answer(
                user_request=request.user_request,
                selection=selection,
                tool_result=None,
            )

            return EnterpriseMCPAgentResult(
                status=EnterpriseMCPRunStatus.NO_TOOL_NEEDED,
                user_request=request.user_request,
                intent=selection.intent,
                selected_tool=selection,
                tool_result=None,
                final_answer=final_answer,
                traces=traces,
            )

        tool = self.gateway.find_tool(
            selection.tool_full_name
        )

        if not tool:
            final_answer = f"没有找到可用工具：{selection.tool_full_name}"

            return EnterpriseMCPAgentResult(
                status=EnterpriseMCPRunStatus.FAILED,
                user_request=request.user_request,
                intent=selection.intent,
                selected_tool=selection,
                tool_result=None,
                final_answer=final_answer,
                traces=traces,
            )

        if tool.risk_level == MCPRiskLevel.HIGH:
            if not request.confirmed_approval_id:
                approval = self.gateway.create_approval(
                    tenant_id=request.tenant_id,
                    user_id=request.user_id,
                    role=request.role,
                    tool_full_name=selection.tool_full_name,
                    arguments=selection.arguments,
                    reason=selection.reason,
                )

                self._trace(
                    traces,
                    "waiting_approval",
                    f"高风险工具等待审批：{approval.approval_id}",
                    {
                        "approval_id": approval.approval_id,
                        "tool": selection.tool_full_name,
                    },
                )

                return EnterpriseMCPAgentResult(
                    status=EnterpriseMCPRunStatus.WAITING_APPROVAL,
                    user_request=request.user_request,
                    intent=selection.intent,
                    selected_tool=selection,
                    tool_result=None,
                    final_answer="该操作属于高风险企业 MCP 工具调用，需要审批确认后才能继续。",
                    approval=approval,
                    traces=traces,
                )

            approval = self.gateway.get_approval(
                request.confirmed_approval_id
            )

            if not approval:
                raise ValueError(
                    f"审批不存在：{request.confirmed_approval_id}"
                )

            if approval.status != "approved":
                raise PermissionError(
                    f"审批状态不是 approved：{approval.status}"
                )

            if approval.tool_full_name != selection.tool_full_name:
                raise ValueError(
                    "审批工具和当前选择工具不匹配。"
                )

            self._trace(
                traces,
                "approval_confirmed",
                f"审批已确认：{approval.approval_id}",
                {
                    "approval_id": approval.approval_id,
                },
            )

        tool_result = self.gateway.call_tool(
            tool_full_name=selection.tool_full_name,
            arguments=selection.arguments,
            tenant_id=request.tenant_id,
            user_id=request.user_id,
            role=request.role,
            confirmed=bool(request.confirmed_approval_id),
        )

        self._trace(
            traces,
            "tool_executed",
            f"工具执行完成：success={tool_result.success}",
            {
                "server": tool_result.server_name,
                "tool": tool_result.tool_name,
                "success": tool_result.success,
            },
        )

        prompt_preview = None

        if selection.intent == EnterpriseMCPIntent.SEARCH_POLICY:
            prompt_preview = self._build_policy_prompt_preview(
                question=request.user_request,
            )

            self._trace(
                traces,
                "prompt_rendered",
                "已渲染客服回复 Prompt。",
                {},
            )

        context = self.context_builder.build_context(
            user_request=request.user_request,
            selection=selection,
            tool_result=tool_result,
        )

        final_answer = self.context_builder.build_final_answer(
            user_request=request.user_request,
            selection=selection,
            tool_result=tool_result,
            prompt_preview=prompt_preview,
        )

        return EnterpriseMCPAgentResult(
            status=EnterpriseMCPRunStatus.SUCCESS
            if tool_result.success
            else EnterpriseMCPRunStatus.FAILED,
            user_request=request.user_request,
            intent=selection.intent,
            selected_tool=selection,
            tool_result=tool_result,
            final_answer=final_answer,
            context=context,
            traces=traces,
        )

    def _build_policy_prompt_preview(
        self,
        question: str,
    ) -> str:
        try:
            resource = self.gateway.read_resource(
                uri="policy://refund",
                role="customer_service",
            )

            return self.gateway.render_prompt(
                server_name="kb-mcp-server",
                prompt_name="customer_service_reply",
                arguments={
                    "question": question,
                    "context": resource["content"],
                },
            )
        except Exception as exc:
            return f"Prompt 渲染失败：{exc}"

    def _trace(
        self,
        traces: list[EnterpriseMCPTrace],
        event: str,
        message: str,
        data: dict,
    ) -> None:
        traces.append(
            EnterpriseMCPTrace(
                event=event,
                message=message,
                data=data,
            )
        )