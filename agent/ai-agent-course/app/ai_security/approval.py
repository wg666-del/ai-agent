import uuid
from dataclasses import asdict

from app.ai_security.schemas import (
    ApprovalRequest,
    RiskLevel,
)


class SecurityApprovalService:
    def __init__(self):
        self.approvals: dict[str, ApprovalRequest] = {}

    def create(
        self,
        run_id: str,
        requester_user_id: str,
        resource_name: str,
        action: str,
        arguments: dict,
        risk_level: RiskLevel,
    ) -> ApprovalRequest:
        approval = ApprovalRequest(
            approval_id=f"approval_{uuid.uuid4().hex[:12]}",
            run_id=run_id,
            requester_user_id=requester_user_id,
            resource_name=resource_name,
            action=action,
            arguments=arguments,
            risk_level=risk_level,
        )

        self.approvals[approval.approval_id] = approval

        return approval

    def approve(
        self,
        approval_id: str,
        approved_by: str,
    ) -> dict:
        approval = self.approvals.get(approval_id)

        if not approval:
            raise ValueError(f"审批不存在：{approval_id}")

        approval.status = "approved"
        approval.approved_by = approved_by

        return asdict(approval)

    def list_all(self) -> list[dict]:
        return [
            asdict(item)
            for item in self.approvals.values()
        ]


security_approval_service = SecurityApprovalService()