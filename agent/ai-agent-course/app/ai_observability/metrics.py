from collections import defaultdict
from dataclasses import asdict

from app.ai_observability.schemas import MetricPoint


class MetricsRegistry:
    def __init__(self):
        self.points: list[MetricPoint] = []

    def record(
        self,
        name: str,
        value: float,
        tags: dict[str, str] | None = None,
    ) -> MetricPoint:
        point = MetricPoint(
            name=name,
            value=value,
            tags=tags or {},
        )

        self.points.append(point)

        return point

    def list_points(self) -> list[dict]:
        return [
            asdict(point)
            for point in self.points
        ]

    def summary(self) -> dict:
        totals: dict[str, float] = defaultdict(float)
        counts: dict[str, int] = defaultdict(int)

        for point in self.points:
            totals[point.name] += point.value
            counts[point.name] += 1

        return {
            name: {
                "sum": round(totals[name], 6),
                "count": counts[name],
                "avg": round(totals[name] / counts[name], 6),
            }
            for name in totals
        }

    def summary_by_tag(
        self,
        metric_name: str,
        tag_name: str,
    ) -> dict[str, float]:
        result: dict[str, float] = defaultdict(float)

        for point in self.points:
            if point.name != metric_name:
                continue

            tag_value = point.tags.get(tag_name, "unknown")
            result[tag_value] += point.value

        return {
            key: round(value, 6)
            for key, value in result.items()
        }


metrics_registry = MetricsRegistry()