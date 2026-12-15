from app.multi_agent_patterns.schemas import (
    CollaborationPattern,
    PatternRecommendation,
)


class MultiAgentPatternRecommender:
    def recommend(
        self,
        user_goal: str,
    ) -> PatternRecommendation:
        warnings: list[str] = []

        if any(word in user_goal for word in ["退款", "售后", "物流", "客服", "转人工"]):
            return PatternRecommendation(
                user_goal=user_goal,
                recommended_pattern=CollaborationPattern.HANDOFF,
                reason="用户目标属于多阶段客服流程，适合用 Handoff 在不同专业 Agent 之间转交。",
                warnings=[],
            )

        if any(word in user_goal for word in ["竞品", "多个", "多份", "多文档", "多地区"]):
            return PatternRecommendation(
                user_goal=user_goal,
                recommended_pattern=CollaborationPattern.PARALLEL,
                reason="任务可以拆成多个独立子任务并行执行，适合 Parallel Workers。",
                warnings=["注意并发成本和结果去重。"],
            )

        if any(word in user_goal for word in ["评审", "决策", "风险", "合规", "投资", "方案对比"]):
            return PatternRecommendation(
                user_goal=user_goal,
                recommended_pattern=CollaborationPattern.DEBATE,
                reason="任务需要多个视角审查和裁决，适合 Debate / Critic 模式。",
                warnings=["需要设置停止条件，避免无休止争论。"],
            )

        if any(word in user_goal for word in ["报告", "流程", "固定步骤", "生成"]):
            return PatternRecommendation(
                user_goal=user_goal,
                recommended_pattern=CollaborationPattern.PIPELINE,
                reason="任务有比较固定的顺序，适合 Pipeline。",
                warnings=[],
            )

        if any(word in user_goal for word in ["长任务", "中间产物", "工作区", "文件"]):
            return PatternRecommendation(
                user_goal=user_goal,
                recommended_pattern=CollaborationPattern.BLACKBOARD,
                reason="任务中间产物较多，适合 Blackboard 共享工作区。",
                warnings=["需要设计读写权限和版本管理。"],
            )

        warnings.append("如果任务很简单，不建议使用 Multi-Agent。")

        return PatternRecommendation(
            user_goal=user_goal,
            recommended_pattern=CollaborationPattern.SUPERVISOR,
            reason="默认推荐 Supervisor，适合企业场景下的可控调度和审计。",
            warnings=warnings,
        )