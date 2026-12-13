from dataclasses import asdict

from app.enterprise_mcp_agent.agent import EnterpriseMCPAgent
from app.enterprise_mcp_agent.gateway import enterprise_mcp_gateway
from app.enterprise_mcp_agent.schemas import EnterpriseMCPAgentRequest


class EnterpriseMCPAgentService:
    def __init__(self):
        self.agent = EnterpriseMCPAgent()
        self.gateway = enterprise_mcp_gateway

    def run(
        self,
        user_request: str,
        tenant_id: str = "tenant_001",
        user_id: str = "anonymous",
        role: str = "customer_service",
        confirmed_approval_id: str | None = None,
    ) -> dict:
        result = self.agent.run(
            EnterpriseMCPAgentRequest(
                user_request=user_request,
                tenant_id=tenant_id,
                user_id=user_id,
                role=role,
                confirmed_approval_id=confirmed_approval_id,
            )
        )

        return asdict(result)

    def list_servers(self) -> list[dict]:
        return self.gateway.list_servers()

    def list_tools(
        self,
        role: str = "customer_service",
    ) -> list[dict]:
        return [
            asdict(tool)
            for tool in self.gateway.list_tools(role)
        ]

    def list_resources(
        self,
        role: str = "customer_service",
    ) -> list[dict]:
        return [
            asdict(resource)
            for resource in self.gateway.list_resources(role)
        ]

    def read_resource(
        self,
        uri: str,
        role: str = "customer_service",
    ) -> dict:
        return self.gateway.read_resource(
            uri=uri,
            role=role,
        )

    def list_prompts(self) -> list[dict]:
        return self.gateway.list_prompts()

    def render_prompt(
        self,
        server_name: str,
        prompt_name: str,
        arguments: dict,
    ) -> dict:
        prompt = self.gateway.render_prompt(
            server_name=server_name,
            prompt_name=prompt_name,
            arguments=arguments,
        )

        return {
            "server_name": server_name,
            "prompt_name": prompt_name,
            "prompt": prompt,
        }

    def approve(
        self,
        approval_id: str,
    ) -> dict:
        return asdict(
            self.gateway.approve(approval_id)
        )

    def reject(
        self,
        approval_id: str,
    ) -> dict:
        return asdict(
            self.gateway.reject(approval_id)
        )

    def list_approvals(self) -> list[dict]:
        return self.gateway.list_approvals()

    def list_traces(self) -> list[dict]:
        return self.gateway.list_traces()

    def clear_traces(self) -> None:
        self.gateway.clear_traces()


enterprise_mcp_agent_service = EnterpriseMCPAgentService()