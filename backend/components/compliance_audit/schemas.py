from pydantic import BaseModel, Field
from typing import Optional


class AuditRequest(BaseModel):
    actor: str = "system"
    action: str
    resource: str
    status: str = "success"
    details: Optional[dict] = None


class ApprovalRequest(BaseModel):
    action: str
    requested_by: str


class ApprovalReview(BaseModel):
    reviewer: str
    decision: str = Field(
        ...,
        pattern="^(Approved|Rejected)$"
    )


class PermissionRequest(BaseModel):
    role: str
    permission: str


class RedactionRequest(BaseModel):
    text: str