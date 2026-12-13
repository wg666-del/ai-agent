from dataclasses import asdict

from app.multi_agent_intro.schemas import MultiAgentRunRequest
from app.multi_agent_intro.supervisor import MultiAgentSupervisor


class MultiAgentIntroService:
    def __init__(self):
        self.supervisor = MultiAgentSupervisor()

    def explain_single_agent_problem(self) -> dict:
        return {
            "single_agent_flow": [
                "接收任务",
                "理解需求",
                "调用工具",
                "分析结果",
                "生成答案",
                "自我审查",
            ],
            "problems": [
                "上下文容易污染",
                "工具太多容易选错",
                "复杂任务容易遗漏步骤",
                "串行执行效率低",
                "自我审查不稳定",
                "权限隔离困难",
            ],
            "multi_agent_solution": [
                "Supervisor 负责拆解和调度",
                "Research Agent 负责资料整理",
                "Data Agent 负责数据分析",
                "Writer Agent 负责报告写作",
                "Reviewer Agent 负责审查",
            ],
        }

    def run(
        self,
        user_goal: str,
        enable_review: bool = True,
    ) -> dict:
        result = self.supervisor.run(
            MultiAgentRunRequest(
                user_goal=user_goal,
                enable_review=enable_review,
            )
        )

        return asdict(result)


multi_agent_intro_service = MultiAgentIntroService()