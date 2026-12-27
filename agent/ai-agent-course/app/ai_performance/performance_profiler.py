from contextlib import contextmanager
from time import time

from app.ai_performance.schemas import PerformanceMetric


class PerformanceProfiler:
    def __init__(self):
        self.metrics: list[PerformanceMetric] = []

    @contextmanager
    def measure(
        self,
        name: str,
        tags: dict[str, str] | None = None,
    ):
        start = time()

        try:
            yield
        finally:
            duration_ms = int(
                (time() - start) * 1000
            )
            self.metrics.append(
                PerformanceMetric(
                    name=name,
                    value=duration_ms,
                    tags=tags or {},
                )
            )

    def record(
        self,
        name: str,
        value: float,
        tags: dict[str, str] | None = None,
    ) -> None:
        self.metrics.append(
            PerformanceMetric(
                name=name,
                value=value,
                tags=tags or {},
            )
        )

    def list_metrics(self) -> list[PerformanceMetric]:
        return self.metrics

    def clear(self) -> None:
        self.metrics.clear()


performance_profiler = PerformanceProfiler()