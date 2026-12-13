from app.enterprise_mcp_agent.schemas import (
    EnterpriseMCPIntent,
    EnterpriseMCPToolResult,
    EnterpriseMCPToolSelection,
)


class EnterpriseMCPContextBuilder:
    def build_context(
        self,
        user_request: str,
        selection: EnterpriseMCPToolSelection,
        tool_result: EnterpriseMCPToolResult | None,
    ) -> str:
        lines = [
            "# Enterprise MCP Agent Context",
            "",
            f"用户请求：{user_request}",
            "",
            "## Tool Selection",
            f"- intent：{selection.intent.value}",
            f"- tool：{selection.tool_full_name}",
            f"- reason：{selection.reason}",
            f"- confidence：{selection.confidence}",
        ]

        if tool_result:
            lines.extend([
                "",
                "## Tool Result",
                f"- server：{tool_result.server_name}",
                f"- tool：{tool_result.tool_name}",
                f"- success：{tool_result.success}",
                f"- risk_level：{tool_result.risk_level.value}",
                f"- confirmed：{tool_result.confirmed}",
                "",
                "### result",
                str(tool_result.result),
                "",
                "### error",
                tool_result.error_message or "",
            ])

        return "\n".join(lines)

    def build_final_answer(
        self,
        user_request: str,
        selection: EnterpriseMCPToolSelection,
        tool_result: EnterpriseMCPToolResult | None,
        prompt_preview: str | None = None,
    ) -> str:
        if not selection.tool_full_name:
            return (
                "这个问题暂时不需要调用企业 MCP 工具，我可以直接回答。\n\n"
                f"你的问题是：{user_request}"
            )

        if not tool_result:
            return (
                f"我已经判断这个问题需要调用 `{selection.tool_full_name}`，"
                "但当前工具还没有执行。"
            )

        if not tool_result.success:
            return (
                f"我尝试调用企业 MCP 工具 `{selection.tool_full_name}`，"
                f"但调用失败：{tool_result.error_message}"
            )

        if selection.intent == EnterpriseMCPIntent.QUERY_ORDER:
            data = tool_result.result or {}

            return (
                f"我帮你查了一下订单 `{data.get('order_id')}`。\n\n"
                f"当前状态：{data.get('status')}\n"
                f"订单金额：{data.get('amount', '未知')}\n"
                f"物流信息：{data.get('logistics') or '暂无物流信息'}\n"
                f"是否支持直接退款：{data.get('can_refund', '未知')}\n\n"
                "这个结果来自企业订单 MCP Server。"
            )

        if selection.intent == EnterpriseMCPIntent.SEARCH_POLICY:
            return (
                "我查了一下企业规则，结果如下：\n\n"
                f"{tool_result.result}\n\n"
                + (
                    f"\n\n本次使用的客服 Prompt 预览：\n{prompt_preview}"
                    if prompt_preview
                    else ""
                )
            )

        if selection.intent == EnterpriseMCPIntent.QUERY_CUSTOMER:
            data = tool_result.result or {}

            return (
                f"客户手机号：{data.get('mobile')}\n"
                f"客户等级：{data.get('level')}\n"
                f"客户标签：{', '.join(data.get('tags', []))}\n"
                f"近期订单：{', '.join(data.get('recent_orders', []))}\n"
                f"风险提示：{data.get('risk_note')}"
            )

        if selection.intent == EnterpriseMCPIntent.REFUND_ORDER:
            return (
                "退款工具已经执行完成。\n\n"
                f"执行结果：{tool_result.result}\n\n"
                "注意：真实生产环境中，这类操作必须保留审批记录、操作人和审计日志。"
            )

        return (
            f"MCP 工具 `{selection.tool_full_name}` 调用成功。\n\n"
            f"结果：{tool_result.result}"
        )