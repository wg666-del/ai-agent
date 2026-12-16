from typing import Literal

from pydantic import BaseModel, Field


class AnalysisRequest(BaseModel):
    question: str = Field(
        min_length=2,
        max_length=2000,
        description="用户自然语言分析需求",
    )


class MetricItem(BaseModel):
    name: str
    value: float
    unit: str


class SalesRow(BaseModel):
    branch: str
    department: str
    employee_id: str
    month: str
    sales: float
    orders: int


class ChartSeries(BaseModel):
    name: str
    data: list[float]


class ChartData(BaseModel):
    type: Literal["line"] = "line"
    title: str
    x_axis: list[str]
    series: list[ChartSeries]


class AnalysisResponse(BaseModel):
    question: str
    scope_description: str
    metrics: list[MetricItem]
    chart: ChartData
    rows: list[SalesRow]
    report: str
    workflow: list[str]