from app.data_analysis_multi_agent.agents import (
    ChartAgent,
    DataAgent,
    InsightAgent,
    MetricAgent,
    ReviewerAgent,
    WriterAgent,
)
from app.data_analysis_multi_agent.schemas import (
    AgentStepResult,
    AnalysisReview,
    BusinessInsight,
    ChartSpec,
    DataAnalysisRunRequest,
    DataAnalysisRunResult,
    DataAnalysisTaskStatus,
    DataQualityReport,
    MetricSummary,
    SalesRecord,
)


class DataAnalysisSupervisor:
    def __init__(self):
        self.data_agent = DataAgent()
        self.metric_agent = MetricAgent()
        self.insight_agent = InsightAgent()
        self.chart_agent = ChartAgent()
        self.writer_agent = WriterAgent()
        self.reviewer_agent = ReviewerAgent()

    def run(
        self,
        request: DataAnalysisRunRequest,
    ) -> DataAnalysisRunResult:
        trace: list[str] = []
        step_results: list[AgentStepResult] = []

        trace.append(
            "Supervisor 接收到数据分析任务。"
        )

        trace.append(
            "Supervisor 创建执行计划：Data -> Metric -> Insight + Chart -> Writer -> Reviewer。"
        )

        data_step = self.data_agent.run(
            csv_text=request.csv_text,
            use_sample_data=request.use_sample_data,
        )
        step_results.append(data_step)
        trace.append(data_step.summary)

        if data_step.status != DataAnalysisTaskStatus.SUCCESS:
            return self._failed_result(
                request=request,
                step_results=step_results,
                trace=trace,
                error_message=data_step.error_message or "数据读取失败",
            )

        records: list[SalesRecord] = data_step.output["records"]
        quality: DataQualityReport = data_step.output["quality"]

        metric_step = self.metric_agent.run(records)
        step_results.append(metric_step)
        trace.append(metric_step.summary)

        if metric_step.status != DataAnalysisTaskStatus.SUCCESS:
            return self._failed_result(
                request=request,
                step_results=step_results,
                trace=trace,
                error_message=metric_step.error_message or "指标计算失败",
            )

        metrics: MetricSummary = metric_step.output

        insight_step = self.insight_agent.run(metrics)
        step_results.append(insight_step)
        trace.append(insight_step.summary)

        insights: list[BusinessInsight] = insight_step.output or []

        chart_step = self.chart_agent.run(metrics)
        step_results.append(chart_step)
        trace.append(chart_step.summary)

        charts: list[ChartSpec] = chart_step.output or []

        writer_step = self.writer_agent.run(
            user_goal=request.user_goal,
            quality=quality,
            metrics=metrics,
            insights=insights,
            charts=charts,
        )
        step_results.append(writer_step)
        trace.append(writer_step.summary)

        report_markdown = writer_step.output or ""

        review: AnalysisReview | None = None

        if request.enable_review:
            review_step = self.reviewer_agent.run(
                report_markdown=report_markdown,
                metrics=metrics,
                insights=insights,
                charts=charts,
            )
            step_results.append(review_step)
            trace.append(review_step.summary)
            review = review_step.output

        trace.append(
            "Supervisor 汇总所有 Agent 输出，生成最终结果。"
        )

        return DataAnalysisRunResult(
            user_goal=request.user_goal,
            metrics=metrics,
            insights=insights,
            charts=charts,
            report_markdown=report_markdown,
            review=review,
            step_results=step_results,
            trace=trace,
        )

    def _failed_result(
        self,
        request: DataAnalysisRunRequest,
        step_results: list[AgentStepResult],
        trace: list[str],
        error_message: str,
    ) -> DataAnalysisRunResult:
        trace.append(
            f"Supervisor 终止任务：{error_message}"
        )

        return DataAnalysisRunResult(
            user_goal=request.user_goal,
            metrics=None,
            insights=[],
            charts=[],
            report_markdown=f"任务执行失败：{error_message}",
            review=None,
            step_results=step_results,
            trace=trace,
        )