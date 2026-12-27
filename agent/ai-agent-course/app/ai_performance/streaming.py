import asyncio

from app.ai_performance.schemas import StreamingEvent


class StreamingSimulator:
    async def stream_answer(
        self,
        answer: str,
        chunk_size: int = 8,
        delay_seconds: float = 0.02,
    ):
        yield StreamingEvent(
            event="run.started",
            data={
                "message": "任务已开始。",
            },
        )

        yield StreamingEvent(
            event="agent.step",
            data={
                "message": "正在分析问题。",
            },
        )

        for index in range(0, len(answer), chunk_size):
            await asyncio.sleep(delay_seconds)
            yield StreamingEvent(
                event="message.delta",
                data={
                    "delta": answer[index:index + chunk_size],
                },
            )

        yield StreamingEvent(
            event="run.finished",
            data={
                "message": "任务完成。",
            },
        )

    async def collect_events(
        self,
        answer: str,
    ) -> list[StreamingEvent]:
        events: list[StreamingEvent] = []

        async for event in self.stream_answer(answer):
            events.append(event)

        return events


streaming_simulator = StreamingSimulator()