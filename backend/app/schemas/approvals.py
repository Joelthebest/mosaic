from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class SubmitApprovalRequest(BaseModel):
    tenant_id: str
    module: str
    entity_type: str
    entity_id: str
    requested_by: str
    assigned_to: Optional[str] = None


class ApprovalDecisionRequest(BaseModel):
    decided_by: str
    decision: str
    note: Optional[str] = None


class ApprovalTaskOut(BaseModel):
    id: str
    tenant_id: str
    module: str
    entity_type: str
    entity_id: str
    requested_by: str
    assigned_to: Optional[str] = None
    status: str
    decision_note: Optional[str] = None
    created_at: Optional[datetime] = None
