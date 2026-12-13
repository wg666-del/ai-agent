from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.multi_agent_intro.service import multi_agent_intro_service
from app.schemas.response import ApiResponse


router = APIRouter()


class MultiAgentIntroRunApiRequest(BaseModel):
    user_goal: str = Field(..., min_length=1)
    enable_review: bool = True


@router.get(
    "/multi-agent-intro/single-agent-problem",
    response_model=ApiResponse[dict],
)
async def single_agent_problem() -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=multi_agent_intro_service.explain_single_agent_problem()
    )


@router.post(
    "/multi-agent-intro/run",
    response_model=ApiResponse[dict],
)
async def run_multi_agent_intro(
    request: MultiAgentIntroRunApiRequest,
) -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=multi_agent_intro_service.run(
            user_goal=request.user_goal,
            enable_review=request.enable_review,
        )
    )


@router.get(
    "/multi-agent-intro/health",
    response_model=ApiResponse[dict],
)
async def health() -> ApiResponse[dict]:
    return ApiResponse[dict](
        data={
            "status": "ok",
            "service": "Multi-Agent Intro"
        }
    )