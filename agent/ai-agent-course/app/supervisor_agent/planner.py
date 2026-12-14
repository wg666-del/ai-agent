import uuid

from app.supervisor_agent.schemas import (
    SupervisorPlan,
    SupervisorTask,
    SupervisorWorkerRole,
)


class SupervisorPlanner:
    def create_plan(
        self,
        user_goal: str,
    ) -> SupervisorPlan:
        tasks: list[SupervisorTask] = []

        research_task_id = self._new_task_id()
        tasks.append(
            SupervisorTask(
                task_id=research_task_id,
                title="背景和任务理解",
                description="理解用户目标，整理任务背景、关键问题和资料需求。",
                preferred_role=SupervisorWorkerRole.RESEARCHER,
                dependencies=[],
            )
        )

        data_task_id = None

        if any(keyword in user_goal for keyword in ["数据", "指标", "销售", "经营", "收入", "分析"]):
            data_task_id = self._new_task_id()
            tasks.append(
                SupervisorTask(
                    task_id=data_task_id,
                    title="数据和指标分析",
                    description="分析关键指标、趋势变化、异常原因和可能的业务解释。",
                    preferred_role=SupervisorWorkerRole.DATA_ANALYST,
                    dependencies=[research_task_id],
                    max_retries=2,
                )
            )

        writer_dependencies = [research_task_id]

        if data_task_id:
            writer_dependencies.append(data_task_id)

        tasks.append(
            SupervisorTask(
                task_id=self._new_task_id(),
                title="结构化报告生成",
                description="基于已有研究和分析结果，生成结构化报告和建议。",
                preferred_role=SupervisorWorkerRole.WRITER,
                dependencies=writer_dependencies,
            )
        )

        return SupervisorPlan(
            plan_id=f"supervisor_plan_{uuid.uuid4().hex[:12]}",
            user_goal=user_goal,
            tasks=tasks,
        )

    def _new_task_id(self) -> str:
        return f"task_{uuid.uuid4().hex[:10]}"