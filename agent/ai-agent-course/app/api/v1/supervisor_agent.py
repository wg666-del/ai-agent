from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.schemas.response import ApiResponse
from app.supervisor_agent.service import supervisor_agent_service


router = APIRouter()


class SupervisorPlanApiRequest(BaseModel):
    user_goal: str = Field(..., min_length=1)


class SupervisorRouteApiRequest(BaseModel):
    task_title: str = Field(..., min_length=1)
    task_description: str = Field(..., min_length=1)
    preferred_role: str = Field(default="general")


class SupervisorRunApiRequest(BaseModel):
    user_goal: str = Field(..., min_length=1)
    enable_review: bool = True
    enable_retry: bool = True


@router.post(
    "/supervisor-agent/plan",
    response_model=ApiResponse[dict],
)
async def create_plan(
    request: SupervisorPlanApiRequest,
) -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=supervisor_agent_service.create_plan(
            request.user_goal
        )
    )


@router.get(
    "/supervisor-agent/workers",
    response_model=ApiResponse[list[dict]],
)
async def list_workers() -> ApiResponse[list[dict]]:
    return ApiResponse[list[dict]](
        data=supervisor_agent_service.list_workers()
    )


@router.post(
    "/supervisor-agent/route",
    response_model=ApiResponse[dict],
)
async def route_task(
    request: SupervisorRouteApiRequest,
) -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=supervisor_agent_service.route_task(
            task_title=request.task_title,
            task_description=request.task_description,
            preferred_role=request.preferred_role,
        )
    )


@router.post(
    "/supervisor-agent/run",
    response_model=ApiResponse[dict],
)
async def run_supervisor(
    request: SupervisorRunApiRequest,
) -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=supervisor_agent_service.run(
            user_goal=request.user_goal,
            enable_review=request.enable_review,
            enable_retry=request.enable_retry,
        )
    )


@router.get(
    "/supervisor-agent/health",
    response_model=ApiResponse[dict],
)
async def health() -> ApiResponse[dict]:
    return ApiResponse[dict](
        data={
            "status": "ok",
            "service": "Supervisor Agent",
        }
    )