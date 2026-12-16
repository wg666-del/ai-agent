from app.agents.workflow import analysis_graph
from app.core.config import get_settings
from app.models.user import CurrentUser
from app.repositories.sales_repository import SalesRepository
from app.schemas.analysis import AnalysisResponse
from app.security.permissions import get_scope_description


class AnalysisService:
    def __init__(self) -> None:
        self.repository = SalesRepository()

    def analyze(
        self,
        question: str,
        user: CurrentUser,
    ) -> AnalysisResponse:
        rows = self.repository.get_authorized_sales(user)

        # 当前版本使用教学数据。
        # 实际项目应从问题中解析时间、分公司、指标等过滤条件，
        # 并在数据库查询层执行过滤。
        result = analysis_graph.invoke(
            {
                "question": question,
                "rows": rows,
            }
        )

        return AnalysisResponse(
            question=question,
            scope_description=get_scope_description(user),
            metrics=result["metrics"],
            chart=result["chart"],
            rows=rows,
            report=result["report"],
            workflow=result["workflow"],
        )