from dataclasses import asdict

from app.data_analysis_multi_agent.sample_data import (
    SALES_SAMPLE_CSV,
    ensure_sample_csv,
)
from app.data_analysis_multi_agent.schemas import (
    DataAnalysisRunRequest,
)
from app.data_analysis_multi_agent.supervisor import (
    DataAnalysisSupervisor,
)


class DataAnalysisMultiAgentService:
    def __init__(self):
        self.supervisor = DataAnalysisSupervisor()

    def get_sample_csv(self) -> dict:
        file_path = ensure_sample_csv()

        return {
            "file_path": file_path,
            "csv_text": SALES_SAMPLE_CSV,
        }

    def run(
        self,
        user_goal: str,
        csv_text: str | None = None,
        use_sample_data: bool = True,
        enable_review: bool = True,
    ) -> dict:
        result = self.supervisor.run(
            DataAnalysisRunRequest(
                user_goal=user_goal,
                csv_text=csv_text,
                use_sample_data=use_sample_data,
                enable_review=enable_review,
            )
        )

        return asdict(result)


data_analysis_multi_agent_service = DataAnalysisMultiAgentService()