from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class AgentRole(str, Enum):
    SUPERVISOR = "supervisor"
    RESEARCHER = "researcher"
    DATA_ANALYST = "data_analyst"
    WRITER = "writer"
    REVIEWER = "reviewer"


class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class MultiAgentTask:
    task_id: str
    title: str
    description: str
    assigned_role: AgentRole
    status: TaskStatus = TaskStatus.PENDING
    result: str | None = None
    error_message: str | None = None


@dataclass
class AgentMessage:
    agent_role: AgentRole
    content: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class WorkerAgentResult:
    agent_role: AgentRole
    task_id: str
    success: bool
    summary: str
    details: str
    warnings: list[str] = field(default_factory=list)


@dataclass
class ReviewResult:
    passed: bool
    issues: list[str]
    suggestions: list[str]


@dataclass
class MultiAgentState:
    user_goal: str
    tasks: list[MultiAgentTask] = field(default_factory=list)
    messages: list[AgentMessage] = field(default_factory=list)
    worker_results: list[WorkerAgentResult] = field(default_factory=list)
    review: ReviewResult | None = None
    final_answer: str | None = None
    trace: list[str] = field(default_factory=list)


@dataclass
class MultiAgentRunRequest:
    user_goal: str
    enable_review: bool = True


@dataclass
class MultiAgentRunResult:
    user_goal: str
    final_answer: str
    tasks: list[MultiAgentTask]
    worker_results: list[WorkerAgentResult]
    review: ReviewResult | None
    trace: list[str]