from app.multi_agent_intro.agents import (
    DataAnalystAgent,
    ResearchAgent,
    ReviewerAgent,
    WriterAgent,
)
from app.multi_agent_intro.schemas import (
    AgentMessage,
    AgentRole,
    MultiAgentRunRequest,
    MultiAgentRunResult,
    MultiAgentState,
    MultiAgentTask,
    TaskStatus,
)
from app.multi_agent_intro.task_decomposer import MultiAgentTaskDecomposer


class MultiAgentSupervisor:
    def __init__(self):
        self.decomposer = MultiAgentTaskDecomposer()
        self.workers = {
            AgentRole.RESEARCHER: ResearchAgent(),
            AgentRole.DATA_ANALYST: DataAnalystAgent(),
            AgentRole.WRITER: WriterAgent(),
        }
        self.reviewer = ReviewerAgent()

    def run(
        self,
        request: MultiAgentRunRequest,
    ) -> MultiAgentRunResult:
        state = MultiAgentState(
            user_goal=request.user_goal
        )

        self._trace(
            state,
            "Supervisor 接收到用户目标。"
        )

        tasks = self.decomposer.decompose(
            request.user_goal
        )
        state.tasks = tasks

        self._trace(
            state,
            f"Supervisor 已拆解任务数量：{len(tasks)}"
        )

        for task in tasks:
            self._execute_task(
                state=state,
                task=task,
            )

        final_draft = self._merge_results(
            state
        )

        if request.enable_review:
            review = self.reviewer.review(final_draft)
            state.review = review

            self._trace(
                state,
                f"Reviewer 审查完成：passed={review.passed}"
            )

            if review.suggestions:
                final_draft += "\n\n## Review 建议\n"
                for item in review.suggestions:
                    final_draft += f"- {item}\n"

        state.final_answer = final_draft

        return MultiAgentRunResult(
            user_goal=state.user_goal,
            final_answer=state.final_answer,
            tasks=state.tasks,
            worker_results=state.worker_results,
            review=state.review,
            trace=state.trace,
        )

    def _execute_task(
        self,
        state: MultiAgentState,
        task: MultiAgentTask,
    ) -> None:
        worker = self.workers.get(task.assigned_role)

        if not worker:
            task.status = TaskStatus.SKIPPED
            task.error_message = f"没有找到对应 Agent：{task.assigned_role.value}"

            self._trace(
                state,
                task.error_message,
            )
            return

        task.status = TaskStatus.RUNNING

        self._trace(
            state,
            f"开始执行任务：{task.title} -> {task.assigned_role.value}"
        )

        context = self._build_context_for_task(
            state=state,
            task=task,
        )

        try:
            result = worker.run(
                task=task,
                context=context,
            )

            state.worker_results.append(result)

            state.messages.append(
                AgentMessage(
                    agent_role=task.assigned_role,
                    content=result.summary,
                    metadata={
                        "task_id": task.task_id,
                    },
                )
            )

            task.status = TaskStatus.SUCCESS
            task.result = result.summary

            self._trace(
                state,
                f"任务执行成功：{task.title}"
            )

        except Exception as exc:
            task.status = TaskStatus.FAILED
            task.error_message = str(exc)

            self._trace(
                state,
                f"任务执行失败：{task.title}，原因：{exc}"
            )

    def _build_context_for_task(
        self,
        state: MultiAgentState,
        task: MultiAgentTask,
    ) -> str:
        previous_results = "\n\n".join(
            f"{result.agent_role.value}：{result.summary}\n{result.details}"
            for result in state.worker_results
        )

        return f"""
用户目标：
{state.user_goal}

当前任务：
{task.title}
{task.description}

已有结果：
{previous_results}
""".strip()

    def _merge_results(
        self,
        state: MultiAgentState,
    ) -> str:
        lines = [
            "# Multi-Agent 执行结果",
            "",
            f"用户目标：{state.user_goal}",
            "",
            "## 一、任务拆解",
        ]

        for task in state.tasks:
            lines.append(
                f"- {task.title}｜{task.assigned_role.value}｜{task.status.value}"
            )

        lines.extend([
            "",
            "## 二、各 Agent 输出",
        ])

        for result in state.worker_results:
            lines.extend([
                "",
                f"### {result.agent_role.value}",
                result.details,
            ])

        lines.extend([
            "",
            "## 三、Supervisor 总结",
            (
                "这个案例说明，Multi-Agent 的价值不是简单增加 Agent 数量，"
                "而是通过角色分工、上下文隔离、工具权限隔离和审查机制，"
                "提升复杂任务的稳定性和可维护性。"
            ),
        ])

        return "\n".join(lines)

    def _trace(
        self,
        state: MultiAgentState,
        message: str,
    ) -> None:
        state.trace.append(message)