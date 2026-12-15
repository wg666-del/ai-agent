from app.multi_agent_patterns.schemas import (
    PatternAgentOutput,
    PatternAgentRole,
)


class ResearchPatternAgent:
    role = PatternAgentRole.RESEARCHER

    def run(
        self,
        goal: str,
        context: str = "",
    ) -> PatternAgentOutput:
        return PatternAgentOutput(
            role=self.role,
            summary="Research Agent 已完成资料整理。",
            details=(
                "研究结论：复杂任务需要角色分工、上下文隔离和结果审查。"
                "如果任务涉及多个资料源，可以先由 Research Agent 整理背景和关键事实。"
            ),
            metadata={
                "goal": goal,
            },
        )


class DataPatternAgent:
    role = PatternAgentRole.DATA_ANALYST

    def run(
        self,
        goal: str,
        context: str = "",
    ) -> PatternAgentOutput:
        return PatternAgentOutput(
            role=self.role,
            summary="Data Agent 已完成数据分析思路。",
            details=(
                "数据分析结论：应先确认收入、订单量、转化率、客单价等指标，"
                "再从渠道、客户、产品和时间维度定位异常。"
            ),
        )


class WriterPatternAgent:
    role = PatternAgentRole.WRITER

    def run(
        self,
        goal: str,
        context: str = "",
    ) -> PatternAgentOutput:
        return PatternAgentOutput(
            role=self.role,
            summary="Writer Agent 已完成报告草稿。",
            details=(
                "# 报告草稿\n\n"
                f"用户目标：{goal}\n\n"
                "核心内容：基于已有研究和分析结果，整理结构化结论、风险和建议。\n\n"
                f"参考上下文：{context[:500]}"
            ),
        )


class ReviewerPatternAgent:
    role = PatternAgentRole.REVIEWER

    def run(
        self,
        goal: str,
        context: str = "",
    ) -> PatternAgentOutput:
        issues = []

        if "报告" not in context:
            issues.append("缺少报告结构。")

        if "风险" not in context:
            issues.append("建议补充风险分析。")

        return PatternAgentOutput(
            role=self.role,
            summary="Reviewer Agent 已完成审查。",
            details=(
                "审查结果："
                + ("；".join(issues) if issues else "结构完整，可以交付。")
            ),
            metadata={
                "issues": issues,
            },
        )


class RiskPatternAgent:
    role = PatternAgentRole.RISK_ANALYST

    def run(
        self,
        goal: str,
        context: str = "",
    ) -> PatternAgentOutput:
        return PatternAgentOutput(
            role=self.role,
            summary="Risk Agent 已完成风险分析。",
            details=(
                "风险分析：需要关注数据口径不一致、来源不足、工具调用失败、"
                "高风险动作缺少审批、多个 Agent 输出冲突等问题。"
            ),
        )


class JudgePatternAgent:
    role = PatternAgentRole.JUDGE

    def run(
        self,
        goal: str,
        context: str = "",
    ) -> PatternAgentOutput:
        return PatternAgentOutput(
            role=self.role,
            summary="Judge Agent 已完成裁决。",
            details=(
                "综合裁决：优先选择结构清晰、证据充分、风险可控的方案。"
                "如果多个 Agent 输出冲突，应保留依据更充分的一方，并标记不确定点。"
            ),
        )


class CustomerServiceAgent:
    role = PatternAgentRole.CUSTOMER_SERVICE

    def run(
        self,
        goal: str,
        context: str = "",
    ) -> PatternAgentOutput:
        if "退款" in goal or "退货" in goal:
            return PatternAgentOutput(
                role=self.role,
                summary="客服 Agent 判断需要转交退款专员。",
                details="用户问题涉及退款，转交 Refund Specialist。",
                handoff_to=PatternAgentRole.REFUND_SPECIALIST,
            )

        if "物流" in goal or "快递" in goal:
            return PatternAgentOutput(
                role=self.role,
                summary="客服 Agent 判断需要转交物流专员。",
                details="用户问题涉及物流，转交 Logistics Specialist。",
                handoff_to=PatternAgentRole.LOGISTICS_SPECIALIST,
            )

        return PatternAgentOutput(
            role=self.role,
            summary="客服 Agent 已直接处理。",
            details="这是普通客服问题，不需要转交。",
        )


class RefundSpecialistAgent:
    role = PatternAgentRole.REFUND_SPECIALIST

    def run(
        self,
        goal: str,
        context: str = "",
    ) -> PatternAgentOutput:
        return PatternAgentOutput(
            role=self.role,
            summary="退款专员已处理退款问题。",
            details="退款规则：未发货订单通常可以申请取消并退款；已发货订单需要走售后流程。",
        )


class LogisticsSpecialistAgent:
    role = PatternAgentRole.LOGISTICS_SPECIALIST

    def run(
        self,
        goal: str,
        context: str = "",
    ) -> PatternAgentOutput:
        return PatternAgentOutput(
            role=self.role,
            summary="物流专员已处理物流问题。",
            details="物流规则：超过 7 天未更新可以联系人工客服排查；显示签收未收到需要发起快递核查。",
        )