import uuid

from app.ai_permissions.schemas import (
    ApprovalRequest,
    ResourceType,
    RiskLevel,
)


class ApprovalService:
    def __init__(self):
        self.approvals: dict[str, ApprovalRequest] = {}

    def create_approval(
        self,
        tenant_id: str,
        requester_user_id: str,
        resource_type: ResourceType,
        resource_id: str,
        action: str,
        arguments: dict,
        risk_level: RiskLevel,
    ) -> ApprovalRequest:
        approval = ApprovalRequest(
            approval_id=f"approval_{uuid.uuid4().hex[:12]}",
            tenant_id=tenant_id,
            requester_user_id=requester_user_id,
            resource_type=resource_type,
            resource_id=resource_id,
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
    ) -> ApprovalRequest:
        approval = self.approvals.get(approval_id)

        if not approval:
            raise ValueError(f"审批不存在：{approval_id}")

        approval.status = "approved"
        approval.approved_by = approved_by

        return approval

    def reject(
        self,
        approval_id: str,
        approved_by: str,
    ) -> ApprovalRequest:
        approval = self.approvals.get(approval_id)

        if not approval:
            raise ValueError(f"审批不存在：{approval_id}")

        approval.status = "rejected"
        approval.approved_by = approved_by

        return approval

    def get(
        self,
        approval_id: str,
    ) -> ApprovalRequest | None:
        return self.approvals.get(approval_id)

    def list_all(self) -> list[ApprovalRequest]:
        return list(self.approvals.values())


approval_service = ApprovalService()