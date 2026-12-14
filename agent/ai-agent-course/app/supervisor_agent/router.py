from app.supervisor_agent.schemas import (
    SupervisorRouteDecision,
    SupervisorTask,
    SupervisorWorkerRole,
    WorkerCapability,
)


class SupervisorRouter:
    def route(
        self,
        task: SupervisorTask,
        capabilities: list[WorkerCapability],
    ) -> SupervisorRouteDecision:
        available_roles = {
            capability.role
            for capability in capabilities
        }

        if task.preferred_role in available_roles:
            return SupervisorRouteDecision(
                task_id=task.task_id,
                selected_role=task.preferred_role,
                reason=f"任务 preferred_role 为 {task.preferred_role.value}，且 Worker 可用。",
                confidence=0.9,
            )

        selected_role = self._fallback_route(
            task=task,
            available_roles=available_roles,
        )

        return SupervisorRouteDecision(
            task_id=task.task_id,
            selected_role=selected_role,
            reason="preferred_role 不可用，已使用 fallback 路由。",
            confidence=0.6,
        )

    def _fallback_route(
        self,
        task: SupervisorTask,
        available_roles: set[SupervisorWorkerRole],
    ) -> SupervisorWorkerRole:
        text = f"{task.title} {task.description}"

        if any(keyword in text for keyword in ["数据", "指标", "分析"]):
            if SupervisorWorkerRole.DATA_ANALYST in available_roles:
                return SupervisorWorkerRole.DATA_ANALYST

        if any(keyword in text for keyword in ["报告", "总结", "输出"]):
            if SupervisorWorkerRole.WRITER in available_roles:
                return SupervisorWorkerRole.WRITER

        if SupervisorWorkerRole.RESEARCHER in available_roles:
            return SupervisorWorkerRole.RESEARCHER

        return SupervisorWorkerRole.GENERAL