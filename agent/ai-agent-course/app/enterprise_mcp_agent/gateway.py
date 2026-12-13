import uuid
from dataclasses import asdict

from app.enterprise_mcp_agent.domain_servers import (
    BaseDomainMCPServer,
    CRMMCPServer,
    KnowledgeBaseMCPServer,
    OrderMCPServer,
)
from app.enterprise_mcp_agent.schemas import (
    EnterpriseMCPApproval,
    EnterpriseMCPResource,
    EnterpriseMCPServer,
    EnterpriseMCPTool,
    EnterpriseMCPToolResult,
    EnterpriseMCPTrace,
    MCPRiskLevel,
)


class EnterpriseMCPGateway:
    """
    企业 MCP Gateway 教学版。

    职责：
    1. 注册多个 MCP Server。
    2. 统一发现工具。
    3. 按角色过滤工具。
    4. 统一调用工具。
    5. 统一读取资源。
    6. 统一渲染 Prompt。
    7. 统一处理审批。
    8. 统一记录 Trace。
    """

    def __init__(self):
        self.server_instances: dict[str, BaseDomainMCPServer] = {}
        self.servers: dict[str, EnterpriseMCPServer] = {}
        self.approvals: dict[str, EnterpriseMCPApproval] = {}
        self.traces: list[EnterpriseMCPTrace] = []

        self.register_server(OrderMCPServer())
        self.register_server(CRMMCPServer())
        self.register_server(KnowledgeBaseMCPServer())

    def register_server(
        self,
        server_instance: BaseDomainMCPServer,
    ) -> None:
        server = server_instance.get_server()

        self.server_instances[server.server_name] = server_instance
        self.servers[server.server_name] = server

        self._trace(
            event="server_registered",
            message=f"注册 MCP Server：{server.server_name}",
            data={
                "server_name": server.server_name,
            },
        )

    def list_servers(self) -> list[dict]:
        return [
            asdict(server)
            for server in self.servers.values()
        ]

    def list_tools(
        self,
        role: str,
    ) -> list[EnterpriseMCPTool]:
        tools: list[EnterpriseMCPTool] = []

        for server in self.servers.values():
            if not server.enabled:
                continue

            for tool in server.tools:
                if role in tool.required_roles:
                    tools.append(tool)

        return tools

    def find_tool(
        self,
        tool_full_name: str,
    ) -> EnterpriseMCPTool | None:
        server_name, tool_name = self._split_tool_full_name(
            tool_full_name
        )

        server = self.servers.get(server_name)

        if not server:
            return None

        for tool in server.tools:
            if tool.name == tool_name:
                return tool

        return None

    def call_tool(
        self,
        tool_full_name: str,
        arguments: dict,
        tenant_id: str,
        user_id: str,
        role: str,
        confirmed: bool = False,
    ) -> EnterpriseMCPToolResult:
        tool = self.find_tool(tool_full_name)

        if not tool:
            result = EnterpriseMCPToolResult(
                server_name="unknown",
                tool_name=tool_full_name,
                success=False,
                error_message=f"工具不存在：{tool_full_name}",
            )
            self._trace(
                event="tool_call_failed",
                message=result.error_message or "",
                data=asdict(result),
            )
            return result

        if role not in tool.required_roles:
            result = EnterpriseMCPToolResult(
                server_name=tool.server_name,
                tool_name=tool.name,
                success=False,
                error_message=f"角色 {role} 无权调用工具 {tool_full_name}",
                risk_level=tool.risk_level,
                confirmed=confirmed,
            )
            self._trace(
                event="permission_denied",
                message=result.error_message or "",
                data=asdict(result),
            )
            return result

        if tool.risk_level == MCPRiskLevel.HIGH and not confirmed:
            result = EnterpriseMCPToolResult(
                server_name=tool.server_name,
                tool_name=tool.name,
                success=False,
                error_message=f"高风险工具 {tool_full_name} 需要人工确认。",
                risk_level=tool.risk_level,
                confirmed=False,
            )
            self._trace(
                event="tool_need_approval",
                message=result.error_message or "",
                data=asdict(result),
            )
            return result

        server_instance = self.server_instances[tool.server_name]

        result = server_instance.call_tool(
            tool_name=tool.name,
            arguments=arguments,
            confirmed=confirmed,
        )

        self._trace(
            event="tool_called",
            message=f"调用工具：{tool_full_name}",
            data={
                "tenant_id": tenant_id,
                "user_id": user_id,
                "role": role,
                "arguments": arguments,
                "result": asdict(result),
            },
        )

        return result

    def create_approval(
        self,
        tenant_id: str,
        user_id: str,
        role: str,
        tool_full_name: str,
        arguments: dict,
        reason: str,
    ) -> EnterpriseMCPApproval:
        approval = EnterpriseMCPApproval(
            approval_id=f"approval_{uuid.uuid4().hex[:12]}",
            tenant_id=tenant_id,
            user_id=user_id,
            role=role,
            tool_full_name=tool_full_name,
            arguments=arguments,
            reason=reason,
            risk_level=MCPRiskLevel.HIGH,
            status="pending",
        )

        self.approvals[approval.approval_id] = approval

        self._trace(
            event="approval_created",
            message=f"创建审批：{approval.approval_id}",
            data=asdict(approval),
        )

        return approval

    def approve(
        self,
        approval_id: str,
    ) -> EnterpriseMCPApproval:
        approval = self.approvals.get(approval_id)

        if not approval:
            raise ValueError(
                f"审批不存在：{approval_id}"
            )

        approval.status = "approved"

        self._trace(
            event="approval_approved",
            message=f"审批通过：{approval_id}",
            data=asdict(approval),
        )

        return approval

    def reject(
        self,
        approval_id: str,
    ) -> EnterpriseMCPApproval:
        approval = self.approvals.get(approval_id)

        if not approval:
            raise ValueError(
                f"审批不存在：{approval_id}"
            )

        approval.status = "rejected"

        self._trace(
            event="approval_rejected",
            message=f"审批拒绝：{approval_id}",
            data=asdict(approval),
        )

        return approval

    def get_approval(
        self,
        approval_id: str,
    ) -> EnterpriseMCPApproval | None:
        return self.approvals.get(approval_id)

    def list_approvals(self) -> list[dict]:
        return [
            asdict(item)
            for item in self.approvals.values()
        ]

    def list_resources(
        self,
        role: str,
    ) -> list[EnterpriseMCPResource]:
        resources: list[EnterpriseMCPResource] = []

        for server in self.servers.values():
            for resource in server.resources:
                if role in resource.required_roles:
                    resources.append(resource)

        return resources

    def read_resource(
        self,
        uri: str,
        role: str,
    ) -> dict:
        for server in self.servers.values():
            for resource in server.resources:
                if resource.uri == uri and role in resource.required_roles:
                    content = self.server_instances[
                        server.server_name
                    ].read_resource(uri)

                    self._trace(
                        event="resource_read",
                        message=f"读取资源：{uri}",
                        data={
                            "server_name": server.server_name,
                            "uri": uri,
                            "role": role,
                        },
                    )

                    return {
                        "server_name": server.server_name,
                        "uri": uri,
                        "title": resource.title,
                        "mime_type": resource.mime_type,
                        "content": content,
                    }

        raise PermissionError(
            f"无权读取或资源不存在：{uri}"
        )

    def list_prompts(self) -> list[dict]:
        prompts = []

        for server in self.servers.values():
            for prompt in server.prompts:
                prompts.append(asdict(prompt))

        return prompts

    def render_prompt(
        self,
        server_name: str,
        prompt_name: str,
        arguments: dict,
    ) -> str:
        server_instance = self.server_instances.get(server_name)

        if not server_instance:
            raise ValueError(
                f"MCP Server 不存在：{server_name}"
            )

        content = server_instance.render_prompt(
            prompt_name,
            arguments,
        )

        self._trace(
            event="prompt_rendered",
            message=f"渲染 Prompt：{server_name}.{prompt_name}",
            data={
                "server_name": server_name,
                "prompt_name": prompt_name,
            },
        )

        return content

    def list_traces(self) -> list[dict]:
        return [
            asdict(item)
            for item in self.traces
        ]

    def clear_traces(self) -> None:
        self.traces.clear()

    def _split_tool_full_name(
        self,
        tool_full_name: str,
    ) -> tuple[str, str]:
        if "." not in tool_full_name:
            raise ValueError(
                f"工具名称必须是 server.tool 格式：{tool_full_name}"
            )

        server_name, tool_name = tool_full_name.split(
            ".",
            1,
        )

        return server_name, tool_name

    def _trace(
        self,
        event: str,
        message: str,
        data: dict | None = None,
    ) -> None:
        self.traces.append(
            EnterpriseMCPTrace(
                event=event,
                message=message,
                data=data or {},
            )
        )


enterprise_mcp_gateway = EnterpriseMCPGateway()