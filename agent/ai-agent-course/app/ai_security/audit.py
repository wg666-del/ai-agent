import uuid
from dataclasses import asdict

from app.ai_security.schemas import (
    SecurityAuditEvent,
    SecurityCheckResult,
    SecurityContext,
)


class SecurityAuditLogger:
    def __init__(self):
        self.events: list[SecurityAuditEvent] = []

    def record(
        self,
        context: SecurityContext,
        event_type: str,
        result: SecurityCheckResult,
        metadata: dict | None = None,
    ) -> SecurityAuditEvent:
        event = SecurityAuditEvent(
            event_id=f"security_audit_{uuid.uuid4().hex[:12]}",
            tenant_id=context.tenant_id,
            user_id=context.user_id,
            agent_id=context.agent_id,
            run_id=context.run_id,
            event_type=event_type,
            decision=result.decision,
            issues=result.issues,
            metadata=metadata or {},
        )

        self.events.append(event)

        return event

    def list_events(self) -> list[dict]:
        return [
            asdict(item)
            for item in self.events
        ]

    def clear(self) -> None:
        self.events.clear()


security_audit_logger = SecurityAuditLogger()