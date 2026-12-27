from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.ai_performance.service import ai_performance_service
from app.schemas.response import ApiResponse


router = APIRouter()


class PromptOptimizeApiRequest(BaseModel):
    prompt: str = Field(..., min_length=1)


class RAGPlanApiRequest(BaseModel):
    query: str = Field(..., min_length=1)


class FullPerformanceApiRequest(BaseModel):
    user_input: str = Field(..., min_length=1)


@router.get(
    "/ai-performance/token-budget/demo",
    response_model=ApiResponse[dict],
)
async def token_budget_demo() -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=ai_performance_service.token_budget_demo()
    )


@router.post(
    "/ai-performance/prompt/optimize",
    response_model=ApiResponse[dict],
)
async def optimize_prompt(
    request: PromptOptimizeApiRequest,
) -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=ai_performance_service.optimize_prompt(
            request.prompt
        )
    )


@router.get(
    "/ai-performance/context/trim/demo",
    response_model=ApiResponse[dict],
)
async def trim_context_demo() -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=ai_performance_service.trim_context_demo()
    )


@router.post(
    "/ai-performance/rag/plan",
    response_model=ApiResponse[dict],
)
async def rag_plan(
    request: RAGPlanApiRequest,
) -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=ai_performance_service.rag_plan(
            request.query
        )
    )


@router.get(
    "/ai-performance/tool/parallel/demo",
    response_model=ApiResponse[dict],
)
async def parallel_tool_demo() -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=await ai_performance_service.parallel_tool_demo()
    )


@router.get(
    "/ai-performance/streaming/demo",
    response_model=ApiResponse[dict],
)
async def streaming_demo() -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=await ai_performance_service.streaming_demo()
    )


@router.post(
    "/ai-performance/full-flow",
    response_model=ApiResponse[dict],
)
async def full_flow(
    request: FullPerformanceApiRequest,
) -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=await ai_performance_service.run_full_performance_flow(
            user_input=request.user_input
        )
    )