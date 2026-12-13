from app.enterprise_mcp_agent.mock_systems import (
    MockCRMSystem,
    MockKnowledgeBaseSystem,
    MockOrderSystem,
)
from app.enterprise_mcp_agent.schemas import (
    EnterpriseMCPPrompt,
    EnterpriseMCPResource,
    EnterpriseMCPServer,
    EnterpriseMCPTool,
    EnterpriseMCPToolResult,
    MCPRiskLevel,
)


class BaseDomainMCPServer:
    def get_server(self) -> EnterpriseMCPServer:
        raise NotImplementedError

    def call_tool(
        self,
        tool_name: str,
        arguments: dict,
        confirmed: bool = False,
    ) -> EnterpriseMCPToolResult:
        raise NotImplementedError

    def read_resource(
        self,
        uri: str,
    ) -> str:
        raise NotImplementedError

    def render_prompt(
        self,
        name: str,
        arguments: dict,
    ) -> str:
        raise NotImplementedError


class OrderMCPServer(BaseDomainMCPServer):
    def __init__(self):
        self.server_name = "order-mcp-server"
        self.order_system = MockOrderSystem()

    def get_server(self) -> EnterpriseMCPServer:
        return EnterpriseMCPServer(
            server_name=self.server_name,
            description="订单系统 MCP Server，提供订单查询和退款操作。",
            tools=[
                EnterpriseMCPTool(
                    server_name=self.server_name,
                    name="query_order_status",
                    description="根据订单号查询订单状态、金额、物流和是否可退款。",
                    input_schema={
                        "type": "object",
                        "properties": {
                            "order_id": {
                                "type": "string",
                                "description": "订单号",
                            }
                        },
                        "required": ["order_id"],
                    },
                    risk_level=MCPRiskLevel.LOW,
                    read_only=True,
                    required_roles=["customer_service", "admin"],
                ),
                EnterpriseMCPTool(
                    server_name=self.server_name,
                    name="refund_order",
                    description="为订单发起退款申请，高风险写操作。",
                    input_schema={
                        "type": "object",
                        "properties": {
                            "order_id": {
                                "type": "string",
                                "description": "订单号",
                            },
                            "reason": {
                                "type": "string",
                                "description": "退款原因",
                            },
                        },
                        "required": ["order_id", "reason"],
                    },
                    risk_level=MCPRiskLevel.HIGH,
                    read_only=False,
                    required_roles=["admin"],
                ),
            ],
            resources=[
                EnterpriseMCPResource(
                    server_name=self.server_name,
                    uri="order://{order_id}",
                    title="订单资源模板",
                    description="根据订单号读取订单信息。",
                    required_roles=["customer_service", "admin"],
                )
            ],
            prompts=[],
        )

    def call_tool(
        self,
        tool_name: str,
        arguments: dict,
        confirmed: bool = False,
    ) -> EnterpriseMCPToolResult:
        if tool_name == "query_order_status":
            return EnterpriseMCPToolResult(
                server_name=self.server_name,
                tool_name=tool_name,
                success=True,
                result=self.order_system.query_order_status(
                    arguments["order_id"]
                ),
                risk_level=MCPRiskLevel.LOW,
                confirmed=confirmed,
            )

        if tool_name == "refund_order":
            return EnterpriseMCPToolResult(
                server_name=self.server_name,
                tool_name=tool_name,
                success=True,
                result=self.order_system.refund_order(
                    order_id=arguments["order_id"],
                    reason=arguments["reason"],
                ),
                risk_level=MCPRiskLevel.HIGH,
                confirmed=confirmed,
            )

        return EnterpriseMCPToolResult(
            server_name=self.server_name,
            tool_name=tool_name,
            success=False,
            error_message=f"工具不存在：{tool_name}",
        )

    def read_resource(
        self,
        uri: str,
    ) -> str:
        if uri.startswith("order://"):
            order_id = uri.replace("order://", "")

            return str(
                self.order_system.query_order_status(order_id)
            )

        raise FileNotFoundError(
            f"资源不存在：{uri}"
        )

    def render_prompt(
        self,
        name: str,
        arguments: dict,
    ) -> str:
        raise ValueError(
            f"order-mcp-server 不支持 prompt：{name}"
        )


class CRMMCPServer(BaseDomainMCPServer):
    def __init__(self):
        self.server_name = "crm-mcp-server"
        self.crm_system = MockCRMSystem()

    def get_server(self) -> EnterpriseMCPServer:
        return EnterpriseMCPServer(
            server_name=self.server_name,
            description="CRM MCP Server，提供客户画像查询。",
            tools=[
                EnterpriseMCPTool(
                    server_name=self.server_name,
                    name="query_customer_profile",
                    description="根据手机号查询客户等级、标签和近期订单。",
                    input_schema={
                        "type": "object",
                        "properties": {
                            "mobile": {
                                "type": "string",
                                "description": "客户手机号",
                            }
                        },
                        "required": ["mobile"],
                    },
                    risk_level=MCPRiskLevel.MEDIUM,
                    read_only=True,
                    required_roles=["customer_service", "admin"],
                )
            ],
            resources=[],
            prompts=[],
        )

    def call_tool(
        self,
        tool_name: str,
        arguments: dict,
        confirmed: bool = False,
    ) -> EnterpriseMCPToolResult:
        if tool_name == "query_customer_profile":
            return EnterpriseMCPToolResult(
                server_name=self.server_name,
                tool_name=tool_name,
                success=True,
                result=self.crm_system.query_customer_profile(
                    arguments["mobile"]
                ),
                risk_level=MCPRiskLevel.MEDIUM,
                confirmed=confirmed,
            )

        return EnterpriseMCPToolResult(
            server_name=self.server_name,
            tool_name=tool_name,
            success=False,
            error_message=f"工具不存在：{tool_name}",
        )

    def read_resource(
        self,
        uri: str,
    ) -> str:
        raise FileNotFoundError(
            f"crm-mcp-server 不支持 resource：{uri}"
        )

    def render_prompt(
        self,
        name: str,
        arguments: dict,
    ) -> str:
        raise ValueError(
            f"crm-mcp-server 不支持 prompt：{name}"
        )


class KnowledgeBaseMCPServer(BaseDomainMCPServer):
    def __init__(self):
        self.server_name = "kb-mcp-server"
        self.kb_system = MockKnowledgeBaseSystem()

    def get_server(self) -> EnterpriseMCPServer:
        return EnterpriseMCPServer(
            server_name=self.server_name,
            description="企业知识库 MCP Server，提供规则检索、资源读取和客服 Prompt。",
            tools=[
                EnterpriseMCPTool(
                    server_name=self.server_name,
                    name="search_policy",
                    description="检索企业退款、物流、售后规则。",
                    input_schema={
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "用户问题或检索关键词",
                            }
                        },
                        "required": ["query"],
                    },
                    risk_level=MCPRiskLevel.LOW,
                    read_only=True,
                    required_roles=["customer_service", "admin"],
                )
            ],
            resources=[
                EnterpriseMCPResource(
                    server_name=self.server_name,
                    uri="policy://refund",
                    title="退款规则",
                    description="企业内部退款规则。",
                    required_roles=["customer_service", "admin"],
                ),
                EnterpriseMCPResource(
                    server_name=self.server_name,
                    uri="policy://logistics",
                    title="物流规则",
                    description="企业内部物流规则。",
                    required_roles=["customer_service", "admin"],
                ),
            ],
            prompts=[
                EnterpriseMCPPrompt(
                    server_name=self.server_name,
                    name="customer_service_reply",
                    description="根据用户问题和参考资料生成客服回复。",
                    arguments=["question", "context"],
                ),
                EnterpriseMCPPrompt(
                    server_name=self.server_name,
                    name="refund_review",
                    description="根据订单信息和退款规则生成退款审核判断。",
                    arguments=["order_info", "policy"],
                ),
            ],
        )

    def call_tool(
        self,
        tool_name: str,
        arguments: dict,
        confirmed: bool = False,
    ) -> EnterpriseMCPToolResult:
        if tool_name == "search_policy":
            return EnterpriseMCPToolResult(
                server_name=self.server_name,
                tool_name=tool_name,
                success=True,
                result=self.kb_system.search_policy(
                    arguments["query"]
                ),
                risk_level=MCPRiskLevel.LOW,
                confirmed=confirmed,
            )

        return EnterpriseMCPToolResult(
            server_name=self.server_name,
            tool_name=tool_name,
            success=False,
            error_message=f"工具不存在：{tool_name}",
        )

    def read_resource(
        self,
        uri: str,
    ) -> str:
        return self.kb_system.read_resource(uri)

    def render_prompt(
        self,
        name: str,
        arguments: dict,
    ) -> str:
        if name == "customer_service_reply":
            return f"""
你是电商客服助手。

用户问题：
{arguments.get("question", "")}

参考资料：
{arguments.get("context", "")}

回答要求：
1. 语气自然、口语化。
2. 只能根据参考资料回答。
3. 不要编造。
4. 涉及退款、赔付等高风险操作时，不要直接承诺。
""".strip()

        if name == "refund_review":
            return f"""
请根据订单信息和退款规则判断是否可以退款。

订单信息：
{arguments.get("order_info", "")}

退款规则：
{arguments.get("policy", "")}

输出：
1. 是否可退
2. 判断依据
3. 是否需要人工确认
4. 客服建议话术
""".strip()

        raise ValueError(
            f"Prompt 不存在：{name}"
        )