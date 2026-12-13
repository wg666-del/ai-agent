from app.multi_agent_intro.schemas import (
    AgentRole,
    MultiAgentTask,
    ReviewResult,
    WorkerAgentResult,
)


class BaseWorkerAgent:
    role: AgentRole

    def run(
        self,
        task: MultiAgentTask,
        context: str,
    ) -> WorkerAgentResult:
        raise NotImplementedError


class ResearchAgent(BaseWorkerAgent):
    role = AgentRole.RESEARCHER

    def run(
        self,
        task: MultiAgentTask,
        context: str,
    ) -> WorkerAgentResult:
        details = """
研究结论：
1. 企业 AI Agent 正在从单点问答走向工作流自动化。
2. 复杂任务通常需要规划、工具调用、知识库检索和结果审查。
3. Multi-Agent 适合把研究、分析、写作、审查拆开处理。
4. MCP 可以为不同 Agent 提供标准化企业工具。
""".strip()

        return WorkerAgentResult(
            agent_role=self.role,
            task_id=task.task_id,
            success=True,
            summary="Research Agent 已完成背景资料整理。",
            details=details,
        )


class DataAnalystAgent(BaseWorkerAgent):
    role = AgentRole.DATA_ANALYST

    def run(
        self,
        task: MultiAgentTask,
        context: str,
    ) -> WorkerAgentResult:
        details = """
数据分析结论：
1. 如果任务涉及多个指标，建议先拆成收入、订单、客户、转化四类指标。
2. 异常分析需要对比环比、同比、渠道、客户分层。
3. 经营分析报告不能只给结论，还要保留指标口径和数据来源。
4. 数据 Agent 适合只负责数据读取、清洗、计算和异常定位。
""".strip()

        return WorkerAgentResult(
            agent_role=self.role,
            task_id=task.task_id,
            success=True,
            summary="Data Analyst Agent 已完成指标分析思路。",
            details=details,
        )


class WriterAgent(BaseWorkerAgent):
    role = AgentRole.WRITER

    def run(
        self,
        task: MultiAgentTask,
        context: str,
    ) -> WorkerAgentResult:
        details = f"""
报告草稿：
基于当前任务目标和已有分析结果，本报告建议采用以下结构：

一、任务背景
说明为什么需要 Multi-Agent。

二、核心问题
单 Agent 在复杂任务中容易遇到上下文污染、工具选择混乱、任务遗漏和缺少审查。

三、解决方案
通过 Supervisor 拆解任务，并让 Research、Data、Writer、Reviewer 等 Agent 分工协作。

四、落地建议
简单任务不要滥用 Multi-Agent；复杂任务要设计角色、权限、上下文和 Trace。

参考上下文：
{context[:500]}
""".strip()

        return WorkerAgentResult(
            agent_role=self.role,
            task_id=task.task_id,
            success=True,
            summary="Writer Agent 已完成报告草稿。",
            details=details,
        )


class ReviewerAgent(BaseWorkerAgent):
    role = AgentRole.REVIEWER

    def review(
        self,
        final_draft: str,
    ) -> ReviewResult:
        issues: list[str] = []
        suggestions: list[str] = []

        if "单 Agent" not in final_draft:
            issues.append("报告没有说明单 Agent 的问题。")
            suggestions.append("补充单 Agent 的局限。")

        if "Multi-Agent" not in final_draft:
            issues.append("报告没有明确解释 Multi-Agent 的价值。")
            suggestions.append("补充 Multi-Agent 的定义和适用场景。")

        if "Trace" not in final_draft:
            suggestions.append("建议补充 Trace 和可观测性设计。")

        return ReviewResult(
            passed=len(issues) == 0,
            issues=issues,
            suggestions=suggestions,
        )