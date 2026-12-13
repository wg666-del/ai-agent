import uuid

from app.multi_agent_intro.schemas import (
    AgentRole,
    MultiAgentTask,
)


class MultiAgentTaskDecomposer:
    """
    教学版任务拆解器。

    生产环境可以替换成：
    1. LLM Structured Output
    2. LangGraph Planner Node
    3. DeepAgents Planning
    """

    def decompose(
        self,
        user_goal: str,
    ) -> list[MultiAgentTask]:
        tasks: list[MultiAgentTask] = []

        tasks.append(
            MultiAgentTask(
                task_id=self._new_task_id(),
                title="背景资料整理",
                description=(
                    "从业务背景和技术架构角度，整理这个任务为什么需要多智能体。"
                ),
                assigned_role=AgentRole.RESEARCHER,
            )
        )

        if any(keyword in user_goal for keyword in ["数据", "指标", "经营", "销售", "分析"]):
            tasks.append(
                MultiAgentTask(
                    task_id=self._new_task_id(),
                    title="数据分析思路",
                    description=(
                        "分析任务中的关键指标、数据口径和可能的异常归因方向。"
                    ),
                    assigned_role=AgentRole.DATA_ANALYST,
                )
            )

        tasks.append(
            MultiAgentTask(
                task_id=self._new_task_id(),
                title="报告草稿生成",
                description=(
                    "基于前面 Agent 的结果，生成结构化报告草稿。"
                ),
                assigned_role=AgentRole.WRITER,
            )
        )

        return tasks

    def _new_task_id(self) -> str:
        return f"task_{uuid.uuid4().hex[:10]}"