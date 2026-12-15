from app.multi_agent_patterns.schemas import (
    BlackboardItem,
    PatternAgentRole,
)


class SharedBlackboard:
    def __init__(self):
        self.items: dict[str, BlackboardItem] = {}

    def write(
        self,
        key: str,
        author: PatternAgentRole,
        content: str,
        metadata: dict | None = None,
    ) -> BlackboardItem:
        item = BlackboardItem(
            key=key,
            author=author,
            content=content,
            metadata=metadata or {},
        )
        self.items[key] = item
        return item

    def read(
        self,
        key: str,
    ) -> BlackboardItem | None:
        return self.items.get(key)

    def list_items(self) -> list[BlackboardItem]:
        return list(self.items.values())

    def export_context(self) -> str:
        lines = ["# Shared Blackboard", ""]

        for item in self.items.values():
            lines.extend([
                f"## {item.key}",
                f"- author：{item.author.value}",
                "",
                item.content,
                "",
            ])

        return "\n".join(lines)