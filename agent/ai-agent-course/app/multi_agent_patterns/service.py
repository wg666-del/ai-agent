from dataclasses import asdict

from app.multi_agent_patterns.patterns import (
    BlackboardPatternRunner,
    DebatePatternRunner,
    HandoffPatternRunner,
    ParallelWorkersPatternRunner,
    PipelinePatternRunner,
    SupervisorPatternRunner,
)
from app.multi_agent_patterns.recommender import MultiAgentPatternRecommender
from app.multi_agent_patterns.schemas import CollaborationPattern


class MultiAgentPatternsService:
    def __init__(self):
        self.recommender = MultiAgentPatternRecommender()
        self.runners = {
            CollaborationPattern.SUPERVISOR: SupervisorPatternRunner(),
            CollaborationPattern.PIPELINE: PipelinePatternRunner(),
            CollaborationPattern.PARALLEL: ParallelWorkersPatternRunner(),
            CollaborationPattern.BLACKBOARD: BlackboardPatternRunner(),
            CollaborationPattern.DEBATE: DebatePatternRunner(),
            CollaborationPattern.HANDOFF: HandoffPatternRunner(),
        }

    def recommend(
        self,
        user_goal: str,
    ) -> dict:
        return asdict(
            self.recommender.recommend(user_goal)
        )

    def run_pattern(
        self,
        pattern: str,
        user_goal: str,
    ) -> dict:
        pattern_enum = CollaborationPattern(pattern)
        runner = self.runners.get(pattern_enum)

        if not runner:
            raise ValueError(
                f"教学版暂未实现该模式：{pattern}"
            )

        result = runner.run(user_goal)

        return asdict(result)

    def compare_all(
        self,
        user_goal: str,
    ) -> dict:
        results = {}

        for pattern in [
            CollaborationPattern.SUPERVISOR,
            CollaborationPattern.PIPELINE,
            CollaborationPattern.PARALLEL,
            CollaborationPattern.BLACKBOARD,
            CollaborationPattern.DEBATE,
            CollaborationPattern.HANDOFF,
        ]:
            results[pattern.value] = self.run_pattern(
                pattern=pattern.value,
                user_goal=user_goal,
            )

        return results


multi_agent_patterns_service = MultiAgentPatternsService()