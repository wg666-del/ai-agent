import asyncio
import time

from app.ai_performance.schemas import ToolExecutionResult


async def mock_query_order() -> ToolExecutionResult:
    start = time.time()
    await asyncio.sleep(0.2)

    return ToolExecutionResult(
        tool_name="query_order",
        success=True,
        latency_ms=int((time.time() - start) * 1000),
        result={
            "order_id": "10001",
            "status": "未发货",
        },
    )


async def mock_query_logistics() -> ToolExecutionResult:
    start = time.time()
    await asyncio.sleep(0.3)

    return ToolExecutionResult(
        tool_name="query_logistics",
        success=True,
        latency_ms=int((time.time() - start) * 1000),
        result={
            "order_id": "10001",
            "logistics_status": "暂无物流信息",
        },
    )


async def mock_query_customer_profile() -> ToolExecutionResult:
    start = time.time()
    await asyncio.sleep(0.25)

    return ToolExecutionResult(
        tool_name="query_customer_profile",
        success=True,
        latency_ms=int((time.time() - start) * 1000),
        result={
            "customer_level": "VIP",
        },
    )


class ParallelToolExecutor:
    async def run_serial(self) -> tuple[list[ToolExecutionResult], int]:
        start = time.time()

        results = [
            await mock_query_order(),
            await mock_query_logistics(),
            await mock_query_customer_profile(),
        ]

        latency_ms = int((time.time() - start) * 1000)

        return results, latency_ms

    async def run_parallel(self) -> tuple[list[ToolExecutionResult], int]:
        start = time.time()

        results = await asyncio.gather(
            mock_query_order(),
            mock_query_logistics(),
            mock_query_customer_profile(),
        )

        latency_ms = int((time.time() - start) * 1000)

        return list(results), latency_ms


parallel_tool_executor = ParallelToolExecutor()