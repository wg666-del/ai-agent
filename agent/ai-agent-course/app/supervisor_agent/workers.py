from app.supervisor_agent.schemas import (
    SupervisorWorkerRole,
    WorkerRunInput,
    WorkerRunOutput,
)


class BaseSupervisorWorker:
    role: SupervisorWorkerRole

    def run(
        self,
        run_input: WorkerRunInput,
    ) -> WorkerRunOutput:
        raise NotImplementedError


class ResearchWorker(BaseSupervisorWorker):
    role = SupervisorWorkerRole.RESEARCHER

    def run(
        self,
        run_input: WorkerRunInput,
    ) -> WorkerRunOutput:
        details = f"""
Research Worker 输出：

任务：
{run_input.task.title}

研究结果：
1. 复杂任务往往需要多个专业角色协作。
2. Supervisor 适合负责任务拆解、调度、结果聚合和异常处理。
3. Worker Agent 应该只关注自己的任务边界。
4. 企业级系统中，Supervisor 需要配合 Trace、权限和审查机制。

上下文摘要：
{run_input.context[:300]}
""".strip()

        return WorkerRunOutput(
            role=self.role,
            task_id=run_input.task.task_id,
            success=True,
            summary="Research Worker 已完成背景研究。",
            details=details,
        )


class DataAnalystWorker(BaseSupervisorWorker):
    role = SupervisorWorkerRole.DATA_ANALYST

    def run(
        self,
        run_input: WorkerRunInput,
    ) -> WorkerRunOutput:
        if "失败测试" in run_input.user_goal and run_input.task.retry_count == 0:
            return WorkerRunOutput(
                role=self.role,
                task_id=run_input.task.task_id,
                success=False,
                summary="Data Analyst Worker 执行失败。",
                details="",
                error_message="模拟数据源超时，首次执行失败。",
            )

        details = f"""
Data Analyst Worker 输出：

分析思路：
1. 先确认指标口径：收入、订单量、转化率、客单价。
2. 再比较趋势：环比、同比、渠道维度、客户分层。
3. 再定位异常：哪个渠道、哪个产品、哪个客户群下降明显。
4. 最后输出经营建议：修复漏斗、优化活动、召回高价值客户。

任务说明：
{run_input.task.description}
""".strip()

        return WorkerRunOutput(
            role=self.role,
            task_id=run_input.task.task_id,
            success=True,
            summary="Data Analyst Worker 已完成数据分析。",
            details=details,
        )


class WriterWorker(BaseSupervisorWorker):
    role = SupervisorWorkerRole.WRITER

    def run(
        self,
        run_input: WorkerRunInput,
    ) -> WorkerRunOutput:
        details = f"""
Writer Worker 输出：

# 结构化报告草稿

## 一、任务目标

{run_input.user_goal}

## 二、已有结论摘要

{run_input.context[:800]}

## 三、初步结论

Supervisor Agent 的价值是把复杂任务拆成多个可执行子任务，并把子任务交给合适的 Worker Agent。
在这个过程中，Supervisor 负责调度、上下文控制、失败重试、结果聚合和最终交付。

## 四、建议

1. 简单任务不要使用 Supervisor。
2. 复杂任务要明确 Agent 职责。
3. 每个 Worker 的上下文要尽量精简。
4. 高风险工具要有审批。
5. 每一步都要记录 Trace。
""".strip()

        return WorkerRunOutput(
            role=self.role,
            task_id=run_input.task.task_id,
            success=True,
            summary="Writer Worker 已完成报告草稿。",
            details=details,
        )


class GeneralWorker(BaseSupervisorWorker):
    role = SupervisorWorkerRole.GENERAL

    def run(
        self,
        run_input: WorkerRunInput,
    ) -> WorkerRunOutput:
        return WorkerRunOutput(
            role=self.role,
            task_id=run_input.task.task_id,
            success=True,
            summary="General Worker 已完成通用任务。",
            details=(
                f"通用处理结果：{run_input.task.title}\n"
                f"任务描述：{run_input.task.description}"
            ),
        )