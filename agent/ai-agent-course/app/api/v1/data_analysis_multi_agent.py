from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.data_analysis_multi_agent.service import (
    data_analysis_multi_agent_service,
)
from app.schemas.response import ApiResponse


router = APIRouter()


class DataAnalysisRunApiRequest(BaseModel):
    user_goal: str = Field(..., min_length=1)
    use_sample_data: bool = True
    enable_review: bool = True


class DataAnalysisRunWithCsvApiRequest(BaseModel):
    user_goal: str = Field(..., min_length=1)
    csv_text: str = Field(..., min_length=1)
    enable_review: bool = True


@router.get(
    "/data-analysis-agent/sample-csv",
    response_model=ApiResponse[dict],
)
async def sample_csv() -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=data_analysis_multi_agent_service.get_sample_csv()
    )


@router.post(
    "/data-analysis-agent/run",
    response_model=ApiResponse[dict],
)
async def run_with_sample(
    request: DataAnalysisRunApiRequest,
) -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=data_analysis_multi_agent_service.run(
            user_goal=request.user_goal,
            use_sample_data=request.use_sample_data,
            enable_review=request.enable_review,
        )
    )


@router.post(
    "/data-analysis-agent/run-with-csv",
    response_model=ApiResponse[dict],
)
async def run_with_csv(
    request: DataAnalysisRunWithCsvApiRequest,
) -> ApiResponse[dict]:
    return ApiResponse[dict](
        data=data_analysis_multi_agent_service.run(
            user_goal=request.user_goal,
            csv_text=request.csv_text,
            use_sample_data=False,
            enable_review=request.enable_review,
        )
    )


@router.get(
    "/data-analysis-agent/health",
    response_model=ApiResponse[dict],
)
async def health() -> ApiResponse[dict]:
    return ApiResponse[dict](
        data={
            "status": "ok",
            "service": "AI Data Analysis Multi-Agent",
        }
    )