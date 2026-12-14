from app.supervisor_agent.schemas import SupervisorReviewResult


class SupervisorReviewer:
    def review(
        self,
        user_goal: str,
        final_answer: str,
    ) -> SupervisorReviewResult:
        issues: list[str] = []
        suggestions: list[str] = []

        score = 100

        if "Supervisor" not in final_answer:
            issues.append("最终回答没有明确说明 Supervisor 的价值。")
            score -= 20

        if "任务" not in final_answer:
            issues.append("最终回答缺少任务拆解相关内容。")
            score -= 15

        if "Trace" not in final_answer:
            suggestions.append("建议补充 Trace 和可观测性设计。")
            score -= 5

        if any(keyword in user_goal for keyword in ["数据", "销售", "经营"]) and "数据" not in final_answer:
            issues.append("用户目标涉及数据分析，但最终回答缺少数据分析内容。")
            score -= 20

        if not suggestions:
            suggestions.append("整体结构完整，可以继续补充真实 LangGraph 版本和生产落地细节。")

        return SupervisorReviewResult(
            passed=len(issues) == 0,
            score=max(score, 0),
            issues=issues,
            suggestions=suggestions,
        )