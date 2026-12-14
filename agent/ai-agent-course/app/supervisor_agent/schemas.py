from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class SupervisorWorkerRole(str, Enum):
    RESEARCHER = "researcher"
    DATA_ANALYST = "data_analyst"
    WRITER = "writer"
    REVIEWER = "reviewer"
    GENERAL = "general"


class SupervisorTaskStatus(str, Enum):
    PENDING = "pending"
    READY = "ready"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"


class SupervisorRunStatus(str, Enum):
    SUCCESS = "success"
    FAILED = "failed"
    PARTIAL_SUCCESS = "partial_success"


@dataclass
class SupervisorTask:
    task_id: str
    title: str
    description: str
    preferred_role: SupervisorWorkerRole
    dependencies: list[str] = field(default_factory=list)
    status: SupervisorTaskStatus = SupervisorTaskStatus.PENDING
    retry_count: int = 0
    max_retries: int = 1
    result: str | None = None
    error_message: str | None = None


@dataclass
class SupervisorPlan:
    plan_id: str
    user_goal: str
    tasks: list[SupervisorTask]


@dataclass
class WorkerCapability:
    role: SupervisorWorkerRole
    name: str
    description: str
    skills: list[str]
    tools: list[str] = field(default_factory=list)


@dataclass
class WorkerRunInput:
    task: SupervisorTask
    user_goal: str
    context: str


@dataclass
class WorkerRunOutput:
    role: SupervisorWorkerRole
    task_id: str
    success: bool
    summary: str
    details: str
    error_message: str | None = None
    warnings: list[str] = field(default_factory=list)


@dataclass
class SupervisorRouteDecision:
    task_id: str
    selected_role: SupervisorWorkerRole
    reason: str
    confidence: float = 0.8


@dataclass
class SupervisorReviewResult:
    passed: bool
    score: int
    issues: list[str]
    suggestions: list[str]


@dataclass
class SupervisorTrace:
    event: str
    message: str
    data: dict[str, Any] = field(default_factory=dict)


@dataclass
class SupervisorState:
    user_goal: str
    plan: SupervisorPlan | None = None
    worker_outputs: list[WorkerRunOutput] = field(default_factory=list)
    review: SupervisorReviewResult | None = None
    final_answer: str | None = None
    traces: list[SupervisorTrace] = field(default_factory=list)


@dataclass
class SupervisorRunRequest:
    user_goal: str
    enable_review: bool = True
    enable_retry: bool = True


@dataclass
class SupervisorRunResult:
    status: SupervisorRunStatus
    user_goal: str
    plan: SupervisorPlan
    worker_outputs: list[WorkerRunOutput]
    review: SupervisorReviewResult | None
    final_answer: str
    traces: list[SupervisorTrace]