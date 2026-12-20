from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.ai_cost_control.service import ai_cost_control_service
from app.schemas.response import ApiResponse


router = APIRouter()


class TokenEstimateApiRequest(BaseModel):
    text: str = Field(..., min_length=1)


class CostEstimateApiRequest(BaseModel):
    model: str = Field(default="demo-smart-model")
    input_tokens: int = Field(default=0, ge=0)
    output_tokens: int = Field(default=0, ge=0)
    cached_input_tokens: int = Field(default=0, ge=0)
    reasoning_tokens: int = Field(default=0, ge=0)


class RateLimitCheckApiRequest(BaseModel):
    scope: str = Field(default="user")
    key: str = Field(..., min_length=1)


class CostControlledRunApiRequest(BaseModel):
    user_input: str = Field(..., min_length=1)
    tenant_id: str = Field(default="tenant_001")
    user_id: str = Field(default="user_001")
    agent_id: str = Field(default="customer_service_agent")
    requested_model: str = Field(default="demo-smart-model")
    user_tier: str = Field(default="standard")


@router.post(
    "/ai-cost-control/tokens/estimate",
    response_model=ApiResponse[dict],
)
async def estimate_tokens(
    request: TokenEstimateApiRequest,
) -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=ai_cost_control_service.estimate_tokens(
            request.text
        )
    )


@router.post(
    "/ai-cost-control/cost/estimate",
    response_model=ApiResponse[dict],
)
async def estimate_cost(
    request: CostEstimateApiRequest,
) -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=ai_cost_control_service.estimate_cost(
            model=request.model,
            input_tokens=request.input_tokens,
            output_tokens=request.output_tokens,
            cached_input_tokens=request.cached_input_tokens,
            reasoning_tokens=request.reasoning_tokens,
        )
    )


@router.post(
    "/ai-cost-control/rate-limit/check",
    response_model=ApiResponse[dict],
)
async def check_rate_limit(
    request: RateLimitCheckApiRequest,
) -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=ai_cost_control_service.check_rate_limit(
            scope=request.scope,
            key=request.key,
        )
    )


@router.post(
    "/ai-cost-control/run",
    response_model=ApiResponse[dict],
)
async def run_with_cost_control(
    request: CostControlledRunApiRequest,
) -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=ai_cost_control_service.run_with_cost_control(
            user_input=request.user_input,
            tenant_id=request.tenant_id,
            user_id=request.user_id,
            agent_id=request.agent_id,
            requested_model=request.requested_model,
            user_tier=request.user_tier,
        )
    )


@router.get(
    "/ai-cost-control/records",
    response_model=ApiResponse[list[dict]],
)
async def list_cost_records() -> ApiResponse[list[dict]]:
    return ApiResponse[list[dict]](
        data=ai_cost_control_service.list_cost_records()
    )


@router.get(
    "/ai-cost-control/summary",
    response_model=ApiResponse[dict],
)
async def cost_summary() -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=ai_cost_control_service.cost_summary()
    )


@router.get(
    "/ai-cost-control/health",
    response_model=ApiResponse[dict],
)
async def health() -> ApiResponse[dict]:
    return ApiResponse[dict](
        data={
            "status": "ok",
            "service": "AI Cost Control",
        }
    )