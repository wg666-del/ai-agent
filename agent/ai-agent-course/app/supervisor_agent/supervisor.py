from dataclasses import asdict

from app.supervisor_agent.planner import SupervisorPlanner
from app.supervisor_agent.registry import worker_registry
from app.supervisor_agent.reviewer import SupervisorReviewer
from app.supervisor_agent.router import SupervisorRouter
from app.supervisor_agent.schemas import (
    SupervisorRunRequest,
    SupervisorRunResult,
    SupervisorRunStatus,
    SupervisorState,
    SupervisorTask,
    SupervisorTaskStatus,
    SupervisorTrace,
    WorkerRunInput,
)


class SupervisorAgent:
    def __init__(self):
        self.planner = SupervisorPlanner()
        self.registry = worker_registry
        self.router = SupervisorRouter()
        self.reviewer = SupervisorReviewer()

    def run(
        self,
        request: SupervisorRunRequest,
    ) -> SupervisorRunResult:
        state = SupervisorState(
            user_goal=request.user_goal
        )

        self._trace(
            state,
            "run_started",
            "Supervisor 开始执行。",
            {
                "user_goal": request.user_goal,
            },
        )

        plan = self.planner.create_plan(
            request.user_goal
        )
        state.plan = plan

        self._trace(
            state,
            "plan_created",
            f"已创建任务计划：{plan.plan_id}",
            {
                "tasks": [asdict(task) for task in plan.tasks],
            },
        )

        self._refresh_ready_tasks(plan.tasks)

        while True:
            ready_task = self._get_next_ready_task(plan.tasks)

            if not ready_task:
                break

            self._execute_task(
                state=state,
                task=ready_task,
                enable_retry=request.enable_retry,
            )

            self._refresh_ready_tasks(plan.tasks)

        final_answer = self._build_final_answer(state)

        if request.enable_review:
            review = self.reviewer.review(
                user_goal=request.user_goal,
                final_answer=final_answer,
            )
            state.review = review

            self._trace(
                state,
                "review_completed",
                f"Review 完成，score={review.score}, passed={review.passed}",
                asdict(review),
            )

            if review.suggestions:
                final_answer += "\n\n## Review 建议\n"
                for suggestion in review.suggestions:
                    final_answer += f"- {suggestion}\n"

        state.final_answer = final_answer

        status = self._determine_status(plan.tasks)

        self._trace(
            state,
            "run_finished",
            f"Supervisor 执行完成，status={status.value}",
            {
                "status": status.value,
            },
        )

        return SupervisorRunResult(
            status=status,
            user_goal=state.user_goal,
            plan=plan,
            worker_outputs=state.worker_outputs,
            review=state.review,
            final_answer=state.final_answer,
            traces=state.traces,
        )

    def _execute_task(
        self,
        state: SupervisorState,
        task: SupervisorTask,
        enable_retry: bool,
    ) -> None:
        task.status = SupervisorTaskStatus.RUNNING

        capabilities = self.registry.list_capabilities()
        decision = self.router.route(
            task=task,
            capabilities=capabilities,
        )

        self._trace(
            state,
            "task_routed",
            f"任务 {task.title} 路由给 {decision.selected_role.value}",
            asdict(decision),
        )

        worker = self.registry.get_worker(decision.selected_role)

        if not worker:
            task.status = SupervisorTaskStatus.FAILED
            task.error_message = f"未找到 Worker：{decision.selected_role.value}"

            self._trace(
                state,
                "worker_not_found",
                task.error_message,
                {},
            )
            return

        context = self._build_task_context(
            state=state,
            task=task,
        )

        while True:
            output = worker.run(
                WorkerRunInput(
                    task=task,
                    user_goal=state.user_goal,
                    context=context,
                )
            )

            if output.success:
                state.worker_outputs.append(output)
                task.status = SupervisorTaskStatus.SUCCESS
                task.result = output.summary

                self._trace(
                    state,
                    "task_success",
                    f"任务成功：{task.title}",
                    {
                        "task_id": task.task_id,
                        "role": output.role.value,
                        "summary": output.summary,
                    },
                )
                return

            task.retry_count += 1
            task.error_message = output.error_message

            self._trace(
                state,
                "task_failed",
                f"任务失败：{task.title}",
                {
                    "task_id": task.task_id,
                    "retry_count": task.retry_count,
                    "error_message": output.error_message,
                },
            )

            if not enable_retry or task.retry_count > task.max_retries:
                task.status = SupervisorTaskStatus.FAILED
                return

            self._trace(
                state,
                "task_retry",
                f"准备重试任务：{task.title}",
                {
                    "task_id": task.task_id,
                    "retry_count": task.retry_count,
                },
            )

    def _refresh_ready_tasks(
        self,
        tasks: list[SupervisorTask],
    ) -> None:
        success_ids = {
            task.task_id
            for task in tasks
            if task.status == SupervisorTaskStatus.SUCCESS
        }

        for task in tasks:
            if task.status != SupervisorTaskStatus.PENDING:
                continue

            if all(dep in success_ids for dep in task.dependencies):
                task.status = SupervisorTaskStatus.READY

    def _get_next_ready_task(
        self,
        tasks: list[SupervisorTask],
    ) -> SupervisorTask | None:
        for task in tasks:
            if task.status == SupervisorTaskStatus.READY:
                return task

        return None

    def _build_task_context(
        self,
        state: SupervisorState,
        task: SupervisorTask,
    ) -> str:
        previous = "\n\n".join(
            f"{output.role.value}：{output.summary}\n{output.details}"
            for output in state.worker_outputs
        )

        return f"""
用户目标：
{state.user_goal}

当前任务：
{task.title}
{task.description}

依赖任务：
{", ".join(task.dependencies) or "无"}

已有 Worker 输出：
{previous or "暂无"}
""".strip()

    def _build_final_answer(
        self,
        state: SupervisorState,
    ) -> str:
        assert state.plan is not None

        lines = [
            "# Supervisor Agent 执行报告",
            "",
            f"用户目标：{state.user_goal}",
            "",
            "## 一、任务计划",
        ]

        for task in state.plan.tasks:
            lines.append(
                f"- {task.title}｜{task.preferred_role.value}｜{task.status.value}"
            )

        lines.extend([
            "",
            "## 二、Worker 输出",
        ])

        for output in state.worker_outputs:
            lines.extend([
                "",
                f"### {output.role.value}",
                output.details,
            ])

        failed_tasks = [
            task for task in state.plan.tasks
            if task.status == SupervisorTaskStatus.FAILED
        ]

        if failed_tasks:
            lines.extend([
                "",
                "## 三、失败任务",
            ])

            for task in failed_tasks:
                lines.append(
                    f"- {task.title}：{task.error_message}"
                )

        lines.extend([
            "",
            "## 四、Supervisor 总结",
            (
                "Supervisor Agent 的核心价值在于：它把复杂目标拆成多个可执行任务，"
                "根据 Worker 能力进行路由，控制每个 Worker 的上下文，"
                "处理失败和重试，并最终把多个 Worker 的结果合并成统一交付物。"
            ),
            "",
            "## 五、Trace 价值",
            (
                "在企业级 Multi-Agent 系统里，Trace 非常关键。"
                "它可以记录每一步任务拆解、路由、执行、失败、重试、审查和最终交付，"
                "方便调试、审计和持续优化。"
            ),
        ])

        return "\n".join(lines)

    def _determine_status(
        self,
        tasks: list[SupervisorTask],
    ) -> SupervisorRunStatus:
        success_count = sum(
            1 for task in tasks
            if task.status == SupervisorTaskStatus.SUCCESS
        )
        failed_count = sum(
            1 for task in tasks
            if task.status == SupervisorTaskStatus.FAILED
        )

        if failed_count == 0:
            return SupervisorRunStatus.SUCCESS

        if success_count > 0:
            return SupervisorRunStatus.PARTIAL_SUCCESS

        return SupervisorRunStatus.FAILED

    def _trace(
        self,
        state: SupervisorState,
        event: str,
        message: str,
        data: dict,
    ) -> None:
        state.traces.append(
            SupervisorTrace(
                event=event,
                message=message,
                data=data,
            )
        )