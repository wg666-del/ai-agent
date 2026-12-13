from app.enterprise_mcp_agent.schemas import (
    EnterpriseMCPIntent,
    EnterpriseMCPTool,
    EnterpriseMCPToolSelection,
)


class EnterpriseMCPIntentRouter:
    """
    教学版意图和工具路由器。

    生产环境可以替换成：
    1. LLM Structured Output
    2. Tool Embedding Router
    3. Rule + LLM Hybrid Router
    """

    def route(
        self,
        user_request: str,
        available_tools: list[EnterpriseMCPTool],
    ) -> EnterpriseMCPToolSelection:
        tool_names = {
            tool.full_name
            for tool in available_tools
        }

        if "退款" in user_request and any(
            keyword in user_request
            for keyword in ["发起", "申请", "帮", "处理"]
        ):
            full_name = "order-mcp-server.refund_order"

            return EnterpriseMCPToolSelection(
                intent=EnterpriseMCPIntent.REFUND_ORDER,
                tool_full_name=full_name if full_name in tool_names else None,
                arguments={
                    "order_id": self._extract_order_id(user_request),
                    "reason": "用户申请退款",
                },
                reason="用户请求发起退款，需要调用订单退款工具。",
                confidence=0.93,
            )

        if "订单" in user_request and any(
            char.isdigit()
            for char in user_request
        ):
            full_name = "order-mcp-server.query_order_status"

            return EnterpriseMCPToolSelection(
                intent=EnterpriseMCPIntent.QUERY_ORDER,
                tool_full_name=full_name if full_name in tool_names else None,
                arguments={
                    "order_id": self._extract_order_id(user_request),
                },
                reason="用户询问订单状态，需要调用订单查询工具。",
                confidence=0.91,
            )

        if any(
            keyword in user_request
            for keyword in ["退款", "售后", "物流", "规则", "可以退", "快递"]
        ):
            full_name = "kb-mcp-server.search_policy"

            return EnterpriseMCPToolSelection(
                intent=EnterpriseMCPIntent.SEARCH_POLICY,
                tool_full_name=full_name if full_name in tool_names else None,
                arguments={
                    "query": user_request,
                },
                reason="用户询问企业规则，需要调用知识库政策检索工具。",
                confidence=0.88,
            )

        if any(
            keyword in user_request
            for keyword in ["客户", "手机号", "会员", "VIP"]
        ):
            full_name = "crm-mcp-server.query_customer_profile"

            return EnterpriseMCPToolSelection(
                intent=EnterpriseMCPIntent.QUERY_CUSTOMER,
                tool_full_name=full_name if full_name in tool_names else None,
                arguments={
                    "mobile": self._extract_mobile(user_request),
                },
                reason="用户询问客户画像，需要调用 CRM 工具。",
                confidence=0.86,
            )

        return EnterpriseMCPToolSelection(
            intent=EnterpriseMCPIntent.GENERAL,
            tool_full_name=None,
            arguments={},
            reason="当前问题不需要调用企业 MCP 工具。",
            confidence=0.6,
        )

    def _extract_order_id(
        self,
        text: str,
    ) -> str:
        digits = "".join(
            char for char in text
            if char.isdigit()
        )

        return digits or "10001"

    def _extract_mobile(
        self,
        text: str,
    ) -> str:
        digits = "".join(
            char for char in text
            if char.isdigit()
        )

        if len(digits) >= 11:
            return digits[:11]

        return "13800000000"