from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.ai_permissions.service import ai_permission_service
from app.schemas.response import ApiResponse


router = APIRouter()


class AgentAccessApiRequest(BaseModel):
    role: str = Field(default="customer_service")
    agent_id: str = Field(..., min_length=1)


class ToolCheckApiRequest(BaseModel):
    role: str = Field(default="customer_service")
    tool_name: str = Field(..., min_length=1)
    arguments: dict = Field(default_factory=dict)


class MCPToolCheckApiRequest(BaseModel):
    role: str = Field(default="customer_service")
    server_name: str = Field(..., min_length=1)
    tool_name: str = Field(..., min_length=1)
    arguments: dict = Field(default_factory=dict)


class MCPResourceCheckApiRequest(BaseModel):
    role: str = Field(default="customer_service")
    server_name: str = Field(..., min_length=1)
    resource_uri: str = Field(..., min_length=1)


@router.post(
    "/ai-permissions/agent/check",
    response_model=ApiResponse[dict],
)
async def check_agent(
    request: AgentAccessApiRequest,
) -> ApiResponse[dict]:
    context = ai_permission_service.demo_context(request.role)

    return ApiResponse[dict](
        data=ai_permission_service.check_agent_access(
            context=context,
            agent_id=request.agent_id,
        )
    )


@router.post(
    "/ai-permissions/tool/check",
    response_model=ApiResponse[dict],
)
async def check_tool(
    request: ToolCheckApiRequest,
) -> ApiResponse[dict]:
    context = ai_permission_service.demo_context(request.role)

    return ApiResponse[dict](
        data=ai_permission_service.check_tool_call(
            context=context,
            tool_name=request.tool_name,
            arguments=request.arguments,
        )
    )


@router.post(
    "/ai-permissions/mcp-tool/check",
    response_model=ApiResponse[dict],
)
async def check_mcp_tool(
    request: MCPToolCheckApiRequest,
) -> ApiResponse[dict]:
    context = ai_permission_service.demo_context(request.role)

    return ApiResponse[dict](
        data=ai_permission_service.check_mcp_tool_call(
            context=context,
            server_name=request.server_name,
            tool_name=request.tool_name,
            arguments=request.arguments,
        )
    )


@router.post(
    "/ai-permissions/mcp-resource/check",
    response_model=ApiResponse[dict],
)
async def check_mcp_resource(
    request: MCPResourceCheckApiRequest,
) -> ApiResponse[dict]:
    context = ai_permission_service.demo_context(request.role)

    return ApiResponse[dict](
        data=ai_permission_service.check_mcp_resource_read(
            context=context,
            server_name=request.server_name,
            resource_uri=request.resource_uri,
        )
    )


@router.post(
    "/ai-permissions/approvals/{approval_id}/approve",
    response_model=ApiResponse[dict],
)
async def approve(
    approval_id: str,
    approved_by: str = "manager_001",
) -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=ai_permission_service.approve(
            approval_id=approval_id,
            approved_by=approved_by,
        )
    )


@router.get(
    "/ai-permissions/approvals",
    response_model=ApiResponse[list[dict]],
)
async def list_approvals() -> ApiResponse[list[dict]]:
    return ApiResponse[list[dict]](
        data=ai_permission_service.list_approvals()
    )


@router.get(
    "/ai-permissions/audit-events",
    response_model=ApiResponse[list[dict]],
)
async def audit_events() -> ApiResponse[list[dict]]:
    return ApiResponse[list[dict]](
        data=ai_permission_service.list_audit_events()
    )