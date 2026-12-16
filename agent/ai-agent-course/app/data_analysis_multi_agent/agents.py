from collections import defaultdict

from app.data_analysis_multi_agent.data_loader import SalesDataLoader
from app.data_analysis_multi_agent.schemas import (
    AgentStepResult,
    AnalysisReview,
    BusinessInsight,
    ChartSpec,
    DataAnalysisAgentRole,
    DataAnalysisTaskStatus,
    DataQualityReport,
    MetricSummary,
    SalesRecord,
)


class DataAgent:
    role = DataAnalysisAgentRole.DATA

    def __init__(self):
        self.loader = SalesDataLoader()

    def run(
        self,
        csv_text: str | None,
        use_sample_data: bool,
    ) -> AgentStepResult:
        try:
            if csv_text:
                records, quality = self.loader.load_from_text(csv_text)
            elif use_sample_data:
                records, quality = self.loader.load_sample()
            else:
                return AgentStepResult(
                    role=self.role,
                    status=DataAnalysisTaskStatus.FAILED,
                    summary="没有提供 CSV 数据，也没有启用示例数据。",
                    error_message="missing_data",
                )

            if quality.missing_fields:
                return AgentStepResult(
                    role=self.role,
                    status=DataAnalysisTaskStatus.FAILED,
                    summary="CSV 字段不完整。",
                    output={
                        "records": records,
                        "quality": quality,
                    },
                    error_message=f"missing_fields={quality.missing_fields}",
                )

            return AgentStepResult(
                role=self.role,
                status=DataAnalysisTaskStatus.SUCCESS,
                summary=f"Data Agent 已读取 {quality.row_count} 行销售数据。",
                output={
                    "records": records,
                    "quality": quality,
                },
            )
        except Exception as exc:
            return AgentStepResult(
                role=self.role,
                status=DataAnalysisTaskStatus.FAILED,
                summary="Data Agent 读取数据失败。",
                error_message=str(exc),
            )


class MetricAgent:
    role = DataAnalysisAgentRole.METRIC

    def run(
        self,
        records: list[SalesRecord],
    ) -> AgentStepResult:
        if not records:
            return AgentStepResult(
                role=self.role,
                status=DataAnalysisTaskStatus.FAILED,
                summary="没有可分析的数据。",
                error_message="empty_records",
            )

        total_revenue = sum(item.revenue for item in records)
        total_orders = sum(item.orders for item in records)
        total_visitors = sum(item.visitors for item in records)
        total_ad_spend = sum(item.ad_spend for item in records)
        total_refunds = sum(item.refunds for item in records)

        monthly_revenue = self._group_sum(
            records,
            key="month",
            value="revenue",
        )
        channel_revenue = self._group_sum(
            records,
            key="channel",
            value="revenue",
        )
        product_revenue = self._group_sum(
            records,
            key="product",
            value="revenue",
        )

        metrics = MetricSummary(
            total_revenue=round(total_revenue, 2),
            total_orders=total_orders,
            total_visitors=total_visitors,
            total_ad_spend=round(total_ad_spend, 2),
            total_refunds=total_refunds,
            conversion_rate=round(total_orders / total_visitors, 4)
            if total_visitors else 0,
            average_order_value=round(total_revenue / total_orders, 2)
            if total_orders else 0,
            ad_roi=round(total_revenue / total_ad_spend, 2)
            if total_ad_spend else 0,
            refund_rate=round(total_refunds / total_orders, 4)
            if total_orders else 0,
            monthly_revenue=monthly_revenue,
            channel_revenue=channel_revenue,
            product_revenue=product_revenue,
        )

        return AgentStepResult(
            role=self.role,
            status=DataAnalysisTaskStatus.SUCCESS,
            summary="Metric Agent 已完成核心指标计算。",
            output=metrics,
        )

    def _group_sum(
        self,
        records: list[SalesRecord],
        key: str,
        value: str,
    ) -> dict[str, float]:
        result: dict[str, float] = defaultdict(float)

        for item in records:
            group_key = getattr(item, key)
            group_value = getattr(item, value)
            result[group_key] += float(group_value)

        return {
            key: round(value, 2)
            for key, value in result.items()
        }


class InsightAgent:
    role = DataAnalysisAgentRole.INSIGHT

    def run(
        self,
        metrics: MetricSummary,
    ) -> AgentStepResult:
        insights: list[BusinessInsight] = []

        monthly_items = sorted(
            metrics.monthly_revenue.items()
        )

        if len(monthly_items) >= 2:
            prev_month, prev_revenue = monthly_items[-2]
            current_month, current_revenue = monthly_items[-1]
            change = current_revenue - prev_revenue
            change_rate = change / prev_revenue if prev_revenue else 0

            if change < 0:
                insights.append(
                    BusinessInsight(
                        title="最近一个月收入下降",
                        finding=(
                            f"{current_month} 收入为 {current_revenue}，"
                            f"相比 {prev_month} 的 {prev_revenue} 下降 "
                            f"{round(abs(change_rate) * 100, 2)}%。"
                        ),
                        evidence=(
                            f"monthly_revenue={metrics.monthly_revenue}"
                        ),
                        suggestion=(
                            "优先排查收入下降月份的渠道投放、商品转化和退款情况。"
                        ),
                        severity="high",
                    )
                )
            else:
                insights.append(
                    BusinessInsight(
                        title="最近一个月收入未继续下降",
                        finding=(
                            f"{current_month} 收入相比 {prev_month} 有所提升或持平。"
                        ),
                        evidence=(
                            f"monthly_revenue={metrics.monthly_revenue}"
                        ),
                        suggestion=(
                            "继续观察增长是否稳定，并分析表现较好的渠道。"
                        ),
                        severity="medium",
                    )
                )

        worst_channel = min(
            metrics.channel_revenue.items(),
            key=lambda item: item[1],
        )
        best_channel = max(
            metrics.channel_revenue.items(),
            key=lambda item: item[1],
        )

        insights.append(
            BusinessInsight(
                title="渠道收入差异明显",
                finding=(
                    f"收入最高渠道是 {best_channel[0]}，收入 {best_channel[1]}；"
                    f"收入最低渠道是 {worst_channel[0]}，收入 {worst_channel[1]}。"
                ),
                evidence=f"channel_revenue={metrics.channel_revenue}",
                suggestion=(
                    "建议对低收入渠道做转化漏斗拆解，判断是流量不足、转化不足还是客单价不足。"
                ),
                severity="medium",
            )
        )

        if metrics.refund_rate > 0.08:
            insights.append(
                BusinessInsight(
                    title="退款率偏高",
                    finding=(
                        f"整体退款率为 {round(metrics.refund_rate * 100, 2)}%，"
                        "可能影响收入质量和用户满意度。"
                    ),
                    evidence=(
                        f"total_refunds={metrics.total_refunds}, "
                        f"total_orders={metrics.total_orders}"
                    ),
                    suggestion=(
                        "建议重点排查退款集中商品、售后原因和承诺不一致问题。"
                    ),
                    severity="high",
                )
            )

        if metrics.ad_roi < 4:
            insights.append(
                BusinessInsight(
                    title="广告 ROI 需要关注",
                    finding=(
                        f"整体广告 ROI 为 {metrics.ad_roi}，需要结合投放渠道进一步判断。"
                    ),
                    evidence=(
                        f"total_revenue={metrics.total_revenue}, "
                        f"total_ad_spend={metrics.total_ad_spend}"
                    ),
                    suggestion=(
                        "建议减少低转化投放，优先保留 ROI 高的渠道和素材。"
                    ),
                    severity="medium",
                )
            )

        return AgentStepResult(
            role=self.role,
            status=DataAnalysisTaskStatus.SUCCESS,
            summary=f"Insight Agent 已生成 {len(insights)} 条业务洞察。",
            output=insights,
        )


class ChartAgent:
    role = DataAnalysisAgentRole.CHART

    def run(
        self,
        metrics: MetricSummary,
    ) -> AgentStepResult:
        charts = [
            self._line_chart(
                chart_id="monthly_revenue",
                title="月度收入趋势",
                data=metrics.monthly_revenue,
            ),
            self._bar_chart(
                chart_id="channel_revenue",
                title="渠道收入对比",
                data=metrics.channel_revenue,
            ),
            self._bar_chart(
                chart_id="product_revenue",
                title="商品收入对比",
                data=metrics.product_revenue,
            ),
        ]

        return AgentStepResult(
            role=self.role,
            status=DataAnalysisTaskStatus.SUCCESS,
            summary=f"Chart Agent 已生成 {len(charts)} 个 ECharts 图表配置。",
            output=charts,
        )

    def _line_chart(
        self,
        chart_id: str,
        title: str,
        data: dict[str, float],
    ) -> ChartSpec:
        x_data = list(data.keys())
        y_data = list(data.values())

        return ChartSpec(
            chart_id=chart_id,
            title=title,
            chart_type="line",
            option={
                "title": {
                    "text": title,
                },
                "tooltip": {
                    "trigger": "axis",
                },
                "xAxis": {
                    "type": "category",
                    "data": x_data,
                },
                "yAxis": {
                    "type": "value",
                },
                "series": [
                    {
                        "name": "收入",
                        "type": "line",
                        "smooth": True,
                        "data": y_data,
                    }
                ],
            },
        )

    def _bar_chart(
        self,
        chart_id: str,
        title: str,
        data: dict[str, float],
    ) -> ChartSpec:
        x_data = list(data.keys())
        y_data = list(data.values())

        return ChartSpec(
            chart_id=chart_id,
            title=title,
            chart_type="bar",
            option={
                "title": {
                    "text": title,
                },
                "tooltip": {
                    "trigger": "axis",
                },
                "xAxis": {
                    "type": "category",
                    "data": x_data,
                },
                "yAxis": {
                    "type": "value",
                },
                "series": [
                    {
                        "name": "收入",
                        "type": "bar",
                        "data": y_data,
                    }
                ],
            },
        )


class WriterAgent:
    role = DataAnalysisAgentRole.WRITER

    def run(
        self,
        user_goal: str,
        quality: DataQualityReport,
        metrics: MetricSummary,
        insights: list[BusinessInsight],
        charts: list[ChartSpec],
    ) -> AgentStepResult:
        lines = [
            "# AI 数据分析 Multi-Agent 报告",
            "",
            f"## 一、分析目标",
            "",
            user_goal,
            "",
            "## 二、数据概览",
            "",
            f"- 数据行数：{quality.row_count}",
            f"- 数据质量警告：{quality.warnings or '暂无'}",
            "",
            "## 三、核心指标",
            "",
            f"- 总收入：{metrics.total_revenue}",
            f"- 总订单数：{metrics.total_orders}",
            f"- 总访客数：{metrics.total_visitors}",
            f"- 转化率：{round(metrics.conversion_rate * 100, 2)}%",
            f"- 客单价：{metrics.average_order_value}",
            f"- 广告 ROI：{metrics.ad_roi}",
            f"- 退款率：{round(metrics.refund_rate * 100, 2)}%",
            "",
            "## 四、月度收入趋势",
            "",
            str(metrics.monthly_revenue),
            "",
            "## 五、业务洞察",
            "",
        ]

        for index, insight in enumerate(insights, start=1):
            lines.extend([
                f"### {index}. {insight.title}",
                "",
                f"- 发现：{insight.finding}",
                f"- 依据：{insight.evidence}",
                f"- 建议：{insight.suggestion}",
                f"- 严重级别：{insight.severity}",
                "",
            ])

        lines.extend([
            "## 六、图表清单",
            "",
        ])

        for chart in charts:
            lines.append(
                f"- {chart.chart_id}：{chart.title}｜{chart.chart_type}"
            )

        lines.extend([
            "",
            "## 七、下个月增长建议",
            "",
            "1. 优先优化收入下降明显的渠道，拆解流量、转化率和客单价。",
            "2. 对退款率偏高的商品做售后原因复盘，减少无效承诺和交付偏差。",
            "3. 保留 ROI 较高的投放渠道，降低低效广告预算。",
            "4. 对社群转化表现较好的链路做复用，沉淀标准转化话术和活动节奏。",
            "",
            "## 八、Multi-Agent 分工说明",
            "",
            "本报告由 Data Agent、Metric Agent、Insight Agent、Chart Agent、Writer Agent 和 Reviewer Agent 协作完成。",
        ])

        return AgentStepResult(
            role=self.role,
            status=DataAnalysisTaskStatus.SUCCESS,
            summary="Writer Agent 已生成 Markdown 分析报告。",
            output="\n".join(lines),
        )


class ReviewerAgent:
    role = DataAnalysisAgentRole.REVIEWER

    def run(
        self,
        report_markdown: str,
        metrics: MetricSummary,
        insights: list[BusinessInsight],
        charts: list[ChartSpec],
    ) -> AgentStepResult:
        issues: list[str] = []
        suggestions: list[str] = []
        score = 100

        required_sections = [
            "分析目标",
            "数据概览",
            "核心指标",
            "业务洞察",
            "图表清单",
            "增长建议",
        ]

        for section in required_sections:
            if section not in report_markdown:
                issues.append(
                    f"报告缺少章节：{section}"
                )
                score -= 10

        if not insights:
            issues.append(
                "报告没有业务洞察。"
            )
            score -= 20

        if not charts:
            suggestions.append(
                "建议补充图表配置，方便前端可视化。"
            )
            score -= 5

        if metrics.total_revenue <= 0:
            issues.append(
                "总收入异常，可能数据读取或字段映射有问题。"
            )
            score -= 20

        if "依据" not in report_markdown:
            suggestions.append(
                "建议每条结论都带数据依据。"
            )
            score -= 5

        review = AnalysisReview(
            score=max(score, 0),
            passed=len(issues) == 0,
            issues=issues,
            suggestions=suggestions or [
                "报告结构完整，可以继续接入真实 CSV 上传和前端图表渲染。"
            ],
        )

        return AgentStepResult(
            role=self.role,
            status=DataAnalysisTaskStatus.SUCCESS,
            summary=f"Reviewer Agent 已完成审查，score={review.score}。",
            output=review,
        )