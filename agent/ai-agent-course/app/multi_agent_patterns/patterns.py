from app.multi_agent_patterns.agents import (
    CustomerServiceAgent,
    DataPatternAgent,
    JudgePatternAgent,
    LogisticsSpecialistAgent,
    RefundSpecialistAgent,
    ResearchPatternAgent,
    ReviewerPatternAgent,
    RiskPatternAgent,
    WriterPatternAgent,
)
from app.multi_agent_patterns.blackboard import SharedBlackboard
from app.multi_agent_patterns.schemas import (
    CollaborationPattern,
    PatternAgentOutput,
    PatternAgentRole,
    PatternRunResult,
)


class PipelinePatternRunner:
    def __init__(self):
        self.research = ResearchPatternAgent()
        self.data = DataPatternAgent()
        self.writer = WriterPatternAgent()
        self.reviewer = ReviewerPatternAgent()

    def run(
        self,
        user_goal: str,
    ) -> PatternRunResult:
        trace = ["Pipeline 开始执行。"]
        outputs: list[PatternAgentOutput] = []

        research = self.research.run(user_goal)
        outputs.append(research)
        trace.append("Research Agent 完成。")

        data = self.data.run(user_goal, research.details)
        outputs.append(data)
        trace.append("Data Agent 完成。")

        writer_context = research.details + "\n\n" + data.details
        draft = self.writer.run(user_goal, writer_context)
        outputs.append(draft)
        trace.append("Writer Agent 完成。")

        review = self.reviewer.run(user_goal, draft.details)
        outputs.append(review)
        trace.append("Reviewer Agent 完成。")

        final_answer = self._merge(user_goal, outputs)

        return PatternRunResult(
            pattern=CollaborationPattern.PIPELINE,
            user_goal=user_goal,
            final_answer=final_answer,
            agent_outputs=outputs,
            trace=trace,
        )

    def _merge(
        self,
        user_goal: str,
        outputs: list[PatternAgentOutput],
    ) -> str:
        lines = [
            "# Pipeline 模式执行结果",
            "",
            f"用户目标：{user_goal}",
            "",
        ]

        for output in outputs:
            lines.extend([
                f"## {output.role.value}",
                output.details,
                "",
            ])

        return "\n".join(lines)


class ParallelWorkersPatternRunner:
    def __init__(self):
        self.research = ResearchPatternAgent()
        self.data = DataPatternAgent()
        self.risk = RiskPatternAgent()
        self.writer = WriterPatternAgent()

    def run(
        self,
        user_goal: str,
    ) -> PatternRunResult:
        trace = ["Parallel Workers 开始执行。"]

        # 教学版同步模拟并行。
        # 生产环境可以用 asyncio.gather。
        research = self.research.run(user_goal)
        data = self.data.run(user_goal)
        risk = self.risk.run(user_goal)

        trace.append("Research / Data / Risk 三个 Worker 已并行模拟完成。")

        context = "\n\n".join([
            research.details,
            data.details,
            risk.details,
        ])

        writer = self.writer.run(user_goal, context)
        trace.append("Aggregator / Writer 已完成结果汇总。")

        outputs = [research, data, risk, writer]

        return PatternRunResult(
            pattern=CollaborationPattern.PARALLEL,
            user_goal=user_goal,
            final_answer=self._merge(user_goal, outputs),
            agent_outputs=outputs,
            trace=trace,
        )

    def _merge(
        self,
        user_goal: str,
        outputs: list[PatternAgentOutput],
    ) -> str:
        return (
            "# Parallel Workers 模式执行结果\n\n"
            f"用户目标：{user_goal}\n\n"
            + "\n\n".join(
                f"## {output.role.value}\n{output.details}"
                for output in outputs
            )
        )


class BlackboardPatternRunner:
    def __init__(self):
        self.blackboard = SharedBlackboard()
        self.research = ResearchPatternAgent()
        self.data = DataPatternAgent()
        self.risk = RiskPatternAgent()
        self.writer = WriterPatternAgent()
        self.reviewer = ReviewerPatternAgent()

    def run(
        self,
        user_goal: str,
    ) -> PatternRunResult:
        trace = ["Blackboard 模式开始执行。"]

        research = self.research.run(user_goal)
        self.blackboard.write(
            key="research_notes",
            author=research.role,
            content=research.details,
        )
        trace.append("Research Agent 写入 research_notes。")

        data = self.data.run(user_goal)
        self.blackboard.write(
            key="data_findings",
            author=data.role,
            content=data.details,
        )
        trace.append("Data Agent 写入 data_findings。")

        risk = self.risk.run(user_goal)
        self.blackboard.write(
            key="risk_analysis",
            author=risk.role,
            content=risk.details,
        )
        trace.append("Risk Agent 写入 risk_analysis。")

        context = self.blackboard.export_context()
        writer = self.writer.run(user_goal, context)
        self.blackboard.write(
            key="draft_report",
            author=writer.role,
            content=writer.details,
        )
        trace.append("Writer Agent 读取 Blackboard 并写入 draft_report。")

        review = self.reviewer.run(user_goal, writer.details)
        self.blackboard.write(
            key="review_comments",
            author=review.role,
            content=review.details,
        )
        trace.append("Reviewer Agent 写入 review_comments。")

        outputs = [research, data, risk, writer, review]

        return PatternRunResult(
            pattern=CollaborationPattern.BLACKBOARD,
            user_goal=user_goal,
            final_answer=(
                "# Blackboard 模式执行结果\n\n"
                + self.blackboard.export_context()
            ),
            agent_outputs=outputs,
            blackboard_items=self.blackboard.list_items(),
            trace=trace,
        )


class DebatePatternRunner:
    def __init__(self):
        self.writer = WriterPatternAgent()
        self.risk = RiskPatternAgent()
        self.reviewer = ReviewerPatternAgent()
        self.judge = JudgePatternAgent()

    def run(
        self,
        user_goal: str,
    ) -> PatternRunResult:
        trace = ["Debate 模式开始执行。"]

        proposal = self.writer.run(
            user_goal,
            "请给出一个正向方案。",
        )
        trace.append("Writer Agent 提出方案。")

        risk = self.risk.run(
            user_goal,
            proposal.details,
        )
        trace.append("Risk Agent 提出风险。")

        review = self.reviewer.run(
            user_goal,
            proposal.details + "\n\n" + risk.details,
        )
        trace.append("Reviewer Agent 审查方案。")

        judge_context = "\n\n".join([
            proposal.details,
            risk.details,
            review.details,
        ])

        judge = self.judge.run(
            user_goal,
            judge_context,
        )
        trace.append("Judge Agent 完成裁决。")

        outputs = [proposal, risk, review, judge]

        return PatternRunResult(
            pattern=CollaborationPattern.DEBATE,
            user_goal=user_goal,
            final_answer=(
                "# Debate / Critic 模式执行结果\n\n"
                + "\n\n".join(
                    f"## {output.role.value}\n{output.details}"
                    for output in outputs
                )
            ),
            agent_outputs=outputs,
            trace=trace,
        )


class HandoffPatternRunner:
    def __init__(self):
        self.agents = {
            PatternAgentRole.CUSTOMER_SERVICE: CustomerServiceAgent(),
            PatternAgentRole.REFUND_SPECIALIST: RefundSpecialistAgent(),
            PatternAgentRole.LOGISTICS_SPECIALIST: LogisticsSpecialistAgent(),
        }

    def run(
        self,
        user_goal: str,
    ) -> PatternRunResult:
        trace = ["Handoff 模式开始执行。"]
        outputs: list[PatternAgentOutput] = []

        active_role = PatternAgentRole.CUSTOMER_SERVICE
        max_steps = 3

        for step in range(max_steps):
            agent = self.agents[active_role]
            output = agent.run(user_goal)
            outputs.append(output)

            trace.append(
                f"step={step + 1}，{active_role.value} 执行完成。"
            )

            if output.handoff_to:
                trace.append(
                    f"{active_role.value} handoff_to {output.handoff_to.value}"
                )
                active_role = output.handoff_to
                continue

            break

        return PatternRunResult(
            pattern=CollaborationPattern.HANDOFF,
            user_goal=user_goal,
            final_answer=(
                "# Handoff 模式执行结果\n\n"
                + "\n\n".join(
                    f"## {output.role.value}\n{output.details}"
                    for output in outputs
                )
            ),
            agent_outputs=outputs,
            trace=trace,
        )


class SupervisorPatternRunner:
    def __init__(self):
        self.pipeline = PipelinePatternRunner()

    def run(
        self,
        user_goal: str,
    ) -> PatternRunResult:
        result = self.pipeline.run(user_goal)
        result.pattern = CollaborationPattern.SUPERVISOR
        result.trace.insert(0, "Supervisor 先拆解任务，再按计划调度 Worker。")
        result.final_answer = (
            "# Supervisor 模式执行结果\n\n"
            "Supervisor 负责拆解任务、选择 Worker、控制上下文、收集结果和最终汇总。\n\n"
            + result.final_answer
        )
        return result