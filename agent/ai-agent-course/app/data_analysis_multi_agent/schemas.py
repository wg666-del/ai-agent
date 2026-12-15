from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class DataAnalysisAgentRole(str, Enum):
    SUPERVISOR = "supervisor"
    DATA = "data_agent"
    METRIC = "metric_agent"
    INSIGHT = "insight_agent"
    CHART = "chart_agent"
    WRITER = "writer_agent"
    REVIEWER = "reviewer_agent"


class DataAnalysisTaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"


@dataclass
class SalesRecord:
    date: str
    month: str
    channel: str
    product: str
    revenue: float
    orders: int
    visitors: int
    ad_spend: float
    refunds: int
    satisfaction: float


@dataclass
class DataQualityReport:
    row_count: int
    missing_fields: list[str]
    warnings: list[str]


@dataclass
class MetricSummary:
    total_revenue: float
    total_orders: int
    total_visitors: int
    total_ad_spend: float
    total_refunds: int
    conversion_rate: float
    average_order_value: float
    ad_roi: float
    refund_rate: float
    monthly_revenue: dict[str, float]
    channel_revenue: dict[str, float]
    product_revenue: dict[str, float]


@dataclass
class BusinessInsight:
    title: str
    finding: str
    evidence: str
    suggestion: str
    severity: str = "medium"


@dataclass
class ChartSpec:
    chart_id: str
    title: str
    chart_type: str
    option: dict[str, Any]


@dataclass
class AgentStepResult:
    role: DataAnalysisAgentRole
    status: DataAnalysisTaskStatus
    summary: str
    output: Any = None
    error_message: str | None = None


@dataclass
class AnalysisReview:
    score: int
    passed: bool
    issues: list[str]
    suggestions: list[str]


@dataclass
class DataAnalysisRunRequest:
    user_goal: str
    csv_text: str | None = None
    use_sample_data: bool = True
    enable_review: bool = True


@dataclass
class DataAnalysisRunResult:
    user_goal: str
    metrics: MetricSummary | None
    insights: list[BusinessInsight]
    charts: list[ChartSpec]
    report_markdown: str
    review: AnalysisReview | None
    step_results: list[AgentStepResult] = field(default_factory=list)
    trace: list[str] = field(default_factory=list)