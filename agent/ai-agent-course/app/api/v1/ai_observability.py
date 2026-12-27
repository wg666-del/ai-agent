from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.ai_observability.service import ai_observability_service
from app.schemas.response import ApiResponse


router = APIRouter()


class StartTraceApiRequest(BaseModel):
    tenant_id: str = Field(default="tenant_001")
    user_id: str = Field(default="user_001")
    agent_id: str = Field(default="enterprise_agent")


class ObserveDemoApiRequest(BaseModel):
    trace_id: str = Field(..., min_length=1)
    parent_span_id: str | None = None


@router.post(
    "/ai-observability/traces/start",
    response_model=ApiResponse[dict],
)
async def start_trace(
    request: StartTraceApiRequest,
) -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=ai_observability_service.start_demo_trace(
            tenant_id=request.tenant_id,
            user_id=request.user_id,
            agent_id=request.agent_id,
        )
    )


@router.post(
    "/ai-observability/demo/llm",
    response_model=ApiResponse[dict],
)
async def observe_llm(
    request: ObserveDemoApiRequest,
) -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=ai_observability_service.observe_llm_demo(
            trace_id=request.trace_id,
            parent_span_id=request.parent_span_id,
        )
    )


@router.post(
    "/ai-observability/demo/rag",
    response_model=ApiResponse[dict],
)
async def observe_rag(
    request: ObserveDemoApiRequest,
) -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=ai_observability_service.observe_rag_demo(
            trace_id=request.trace_id,
            parent_span_id=request.parent_span_id,
        )
    )


@router.post(
    "/ai-observability/demo/tool",
    response_model=ApiResponse[dict],
)
async def observe_tool(
    request: ObserveDemoApiRequest,
) -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=ai_observability_service.observe_tool_demo(
            trace_id=request.trace_id,
            parent_span_id=request.parent_span_id,
        )
    )


@router.post(
    "/ai-observability/demo/mcp",
    response_model=ApiResponse[dict],
)
async def observe_mcp(
    request: ObserveDemoApiRequest,
) -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=ai_observability_service.observe_mcp_demo(
            trace_id=request.trace_id,
            parent_span_id=request.parent_span_id,
        )
    )


@router.post(
    "/ai-observability/demo/full-flow",
    response_model=ApiResponse[dict],
)
async def full_flow() -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=ai_observability_service.run_full_observability_flow()
    )


@router.get(
    "/ai-observability/traces",
    response_model=ApiResponse[list[dict]],
)
async def list_traces() -> ApiResponse[list[dict]]:
    return ApiResponse[list[dict]](
        data=ai_observability_service.list_traces()
    )


@router.get(
    "/ai-observability/traces/{trace_id}",
    response_model=ApiResponse[dict],
)
async def get_trace(
    trace_id: str,
) -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=ai_observability_service.get_trace(trace_id)
    )


@router.get(
    "/ai-observability/traces/{trace_id}/tree",
    response_model=ApiResponse[dict],
)
async def get_trace_tree(
    trace_id: str,
) -> ApiResponse[dict]:
    return ApiResponse[dict](
        data={
            "tree": ai_observability_service.get_trace_tree(trace_id)
        }
    )


@router.get(
    "/ai-observability/metrics",
    response_model=ApiResponse[list[dict]],
)
async def list_metrics() -> ApiResponse[list[dict]]:
    return ApiResponse[list[dict]](
        data=ai_observability_service.list_metrics()
    )


@router.get(
    "/ai-observability/metrics/summary",
    response_model=ApiResponse[dict],
)
async def metrics_summary() -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=ai_observability_service.metrics_summary()
    )