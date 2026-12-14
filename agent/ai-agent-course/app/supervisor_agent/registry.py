from app.supervisor_agent.schemas import (
    SupervisorWorkerRole,
    WorkerCapability,
)
from app.supervisor_agent.workers import (
    BaseSupervisorWorker,
    DataAnalystWorker,
    GeneralWorker,
    ResearchWorker,
    WriterWorker,
)


class WorkerRegistry:
    def __init__(self):
        self.workers: dict[SupervisorWorkerRole, BaseSupervisorWorker] = {}
        self.capabilities: dict[SupervisorWorkerRole, WorkerCapability] = {}

        self.register(
            ResearchWorker(),
            WorkerCapability(
                role=SupervisorWorkerRole.RESEARCHER,
                name="Research Worker",
                description="负责背景资料整理、资料检索思路、业务调研。",
                skills=["research", "summary", "background"],
                tools=["search_kb", "web_search"],
            ),
        )

        self.register(
            DataAnalystWorker(),
            WorkerCapability(
                role=SupervisorWorkerRole.DATA_ANALYST,
                name="Data Analyst Worker",
                description="负责指标分析、数据口径、趋势和异常归因。",
                skills=["data_analysis", "metrics", "sql", "insight"],
                tools=["query_sql", "read_csv", "chart"],
            ),
        )

        self.register(
            WriterWorker(),
            WorkerCapability(
                role=SupervisorWorkerRole.WRITER,
                name="Writer Worker",
                description="负责结构化报告、总结、最终表达。",
                skills=["writing", "report", "markdown"],
                tools=["write_report"],
            ),
        )

        self.register(
            GeneralWorker(),
            WorkerCapability(
                role=SupervisorWorkerRole.GENERAL,
                name="General Worker",
                description="负责无法归类的通用任务。",
                skills=["general"],
                tools=[],
            ),
        )

    def register(
        self,
        worker: BaseSupervisorWorker,
        capability: WorkerCapability,
    ) -> None:
        self.workers[capability.role] = worker
        self.capabilities[capability.role] = capability

    def get_worker(
        self,
        role: SupervisorWorkerRole,
    ) -> BaseSupervisorWorker | None:
        return self.workers.get(role)

    def list_capabilities(self) -> list[WorkerCapability]:
        return list(self.capabilities.values())


worker_registry = WorkerRegistry()