from dataclasses import asdict

from app.supervisor_agent.planner import SupervisorPlanner
from app.supervisor_agent.registry import worker_registry
from app.supervisor_agent.router import SupervisorRouter
from app.supervisor_agent.schemas import SupervisorRunRequest
from app.supervisor_agent.supervisor import SupervisorAgent


class SupervisorAgentService:
    def __init__(self):
        self.supervisor = SupervisorAgent()
        self.planner = SupervisorPlanner()
        self.router = SupervisorRouter()
        self.registry = worker_registry

    def create_plan(
        self,
        user_goal: str,
    ) -> dict:
        return asdict(
            self.planner.create_plan(user_goal)
        )

    def list_workers(self) -> list[dict]:
        return [
            asdict(item)
            for item in self.registry.list_capabilities()
        ]

    def route_task(
        self,
        task_title: str,
        task_description: str,
        preferred_role: str = "general",
    ) -> dict:
        from app.supervisor_agent.schemas import (
            SupervisorTask,
            SupervisorWorkerRole,
        )

        task = SupervisorTask(
            task_id="task_demo",
            title=task_title,
            description=task_description,
            preferred_role=SupervisorWorkerRole(preferred_role),
        )

        decision = self.router.route(
            task=task,
            capabilities=self.registry.list_capabilities(),
        )

        return asdict(decision)

    def run(
        self,
        user_goal: str,
        enable_review: bool = True,
        enable_retry: bool = True,
    ) -> dict:
        result = self.supervisor.run(
            SupervisorRunRequest(
                user_goal=user_goal,
                enable_review=enable_review,
                enable_retry=enable_retry,
            )
        )

        return asdict(result)


supervisor_agent_service = SupervisorAgentService()