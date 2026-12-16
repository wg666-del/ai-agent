from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.models.user import CurrentUser
from app.schemas.analysis import AnalysisRequest, AnalysisResponse
from app.services.analysis_service import AnalysisService

router = APIRouter(prefix="/analysis", tags=["analysis"])

analysis_service = AnalysisService()


@router.post("", response_model=AnalysisResponse)
def analyze(
    request: AnalysisRequest,
    user: CurrentUser = Depends(get_current_user),
) -> AnalysisResponse:
    return analysis_service.analyze(
        question=request.question,
        user=user,
    )