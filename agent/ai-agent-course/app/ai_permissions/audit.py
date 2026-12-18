import uuid
from dataclasses import asdict

from app.ai_permissions.schemas import (
    AuditEvent,
    PermissionDecision,
    ResourceRef,
    UserContext,
)


class AuditLogger:
    def __init__(self):
        self.events: list[AuditEvent] = []

    def record(
        self,
        context: UserContext,
        resource: ResourceRef,
        action: str,
        decision: PermissionDecision,
        reason: str,
        metadata: dict | None = None,
    ) -> AuditEvent:
        event = AuditEvent(
            event_id=f"audit_{uuid.uuid4().hex[:12]}",
            tenant_id=context.tenant_id,
            user_id=context.user_id,
            resource_type=resource.resource_type,
            resource_id=resource.resource_id,
            action=action,
            decision=decision,
            reason=reason,
            metadata=metadata or {},
        )

        self.events.append(event)

        return event

    def list_events(self) -> list[dict]:
        return [
            asdict(event)
            for event in self.events
        ]

    def clear(self) -> None:
        self.events.clear()


audit_logger = AuditLogger()