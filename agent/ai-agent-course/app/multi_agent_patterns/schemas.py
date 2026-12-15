from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class CollaborationPattern(str, Enum):
    SUPERVISOR = "supervisor"
    HANDOFF = "handoff"
    PIPELINE = "pipeline"
    PARALLEL = "parallel"
    BLACKBOARD = "blackboard"
    DEBATE = "debate"
    HIERARCHICAL = "hierarchical"
    SWARM = "swarm"


class PatternAgentRole(str, Enum):
    SUPERVISOR = "supervisor"
    RESEARCHER = "researcher"
    DATA_ANALYST = "data_analyst"
    WRITER = "writer"
    REVIEWER = "reviewer"
    RISK_ANALYST = "risk_analyst"
    JUDGE = "judge"
    CUSTOMER_SERVICE = "customer_service"
    REFUND_SPECIALIST = "refund_specialist"
    LOGISTICS_SPECIALIST = "logistics_specialist"


@dataclass
class PatternAgentOutput:
    role: PatternAgentRole
    summary: str
    details: str
    handoff_to: PatternAgentRole | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class BlackboardItem:
    key: str
    author: PatternAgentRole
    content: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class PatternRunResult:
    pattern: CollaborationPattern
    user_goal: str
    final_answer: str
    agent_outputs: list[PatternAgentOutput] = field(default_factory=list)
    blackboard_items: list[BlackboardItem] = field(default_factory=list)
    trace: list[str] = field(default_factory=list)


@dataclass
class PatternRecommendation:
    user_goal: str
    recommended_pattern: CollaborationPattern
    reason: str
    warnings: list[str] = field(default_factory=list)