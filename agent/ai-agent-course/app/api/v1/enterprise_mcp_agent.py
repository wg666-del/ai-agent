from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.enterprise_mcp_agent.service import enterprise_mcp_agent_service
from app.schemas.response import ApiResponse


router = APIRouter()


class EnterpriseMCPAgentRunApiRequest(BaseModel):
    user_request: str = Field(..., min_length=1)
    tenant_id: str = Field(default="tenant_001")
    user_id: str = Field(default="anonymous")
    role: str = Field(default="customer_service")
    confirmed_approval_id: str | None = None


class EnterpriseMCPPromptRenderApiRequest(BaseModel):
    server_name: str = Field(..., min_length=1)
    prompt_name: str = Field(..., min_length=1)
    arguments: dict = Field(default_factory=dict)


@router.get(
    "/enterprise-mcp-agent/servers",
    response_model=ApiResponse[list[dict]],
)
async def list_servers() -> ApiResponse[list[dict]]:
    return ApiResponse[list[dict]](
        data=enterprise_mcp_agent_service.list_servers()
    )


@router.get(
    "/enterprise-mcp-agent/tools",
    response_model=ApiResponse[list[dict]],
)
async def list_tools(
    role: str = "customer_service",
) -> ApiResponse[list[dict]]:
    return ApiResponse[list[dict]](
        data=enterprise_mcp_agent_service.list_tools(role)
    )


@router.post(
    "/enterprise-mcp-agent/run",
    response_model=ApiResponse[dict],
)
async def run_agent(
    request: EnterpriseMCPAgentRunApiRequest,
) -> ApiResponse[dict]:
    result = enterprise_mcp_agent_service.run(
        user_request=request.user_request,
        tenant_id=request.tenant_id,
        user_id=request.user_id,
        role=request.role,
        confirmed_approval_id=request.confirmed_approval_id,
    )

    return ApiResponse[dict](
        data=result
    )


@router.get(
    "/enterprise-mcp-agent/resources",
    response_model=ApiResponse[list[dict]],
)
async def list_resources(
    role: str = "customer_service",
) -> ApiResponse[list[dict]]:
    return ApiResponse[list[dict]](
        data=enterprise_mcp_agent_service.list_resources(role)
    )


@router.get(
    "/enterprise-mcp-agent/resources/read",
    response_model=ApiResponse[dict],
)
async def read_resource(
    uri: str,
    role: str = "customer_service",
) -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=enterprise_mcp_agent_service.read_resource(
            uri=uri,
            role=role,
        )
    )


@router.get(
    "/enterprise-mcp-agent/prompts",
    response_model=ApiResponse[list[dict]],
)
async def list_prompts() -> ApiResponse[list[dict]]:
    return ApiResponse[list[dict]](
        data=enterprise_mcp_agent_service.list_prompts()
    )


@router.post(
    "/enterprise-mcp-agent/prompts/render",
    response_model=ApiResponse[dict],
)
async def render_prompt(
    request: EnterpriseMCPPromptRenderApiRequest,
) -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=enterprise_mcp_agent_service.render_prompt(
            server_name=request.server_name,
            prompt_name=request.prompt_name,
            arguments=request.arguments,
        )
    )


@router.get(
    "/enterprise-mcp-agent/approvals",
    response_model=ApiResponse[list[dict]],
)
async def list_approvals() -> ApiResponse[list[dict]]:
    return ApiResponse[list[dict]](
        data=enterprise_mcp_agent_service.list_approvals()
    )


@router.post(
    "/enterprise-mcp-agent/approvals/{approval_id}/approve",
    response_model=ApiResponse[dict],
)
async def approve(
    approval_id: str,
) -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=enterprise_mcp_agent_service.approve(
            approval_id
        )
    )


@router.post(
    "/enterprise-mcp-agent/approvals/{approval_id}/reject",
    response_model=ApiResponse[dict],
)
async def reject(
    approval_id: str,
) -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=enterprise_mcp_agent_service.reject(
            approval_id
        )
    )


@router.get(
    "/enterprise-mcp-agent/traces",
    response_model=ApiResponse[list[dict]],
)
async def list_traces() -> ApiResponse[list[dict]]:
    return ApiResponse[list[dict]](
        data=enterprise_mcp_agent_service.list_traces()
    )


@router.delete(
    "/enterprise-mcp-agent/traces",
    response_model=ApiResponse[dict],
)
async def clear_traces() -> ApiResponse[dict]:
    enterprise_mcp_agent_service.clear_traces()

    return ApiResponse[dict](
        data={
            "message": "traces cleared"
        }
    )