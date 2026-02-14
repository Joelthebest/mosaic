from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.approvals import ApprovalTask
from app.models.rfq import QuoteDraft
from app.schemas.approvals import ApprovalDecisionRequest, ApprovalTaskOut
from app.services.audit_service import create_audit_event

router = APIRouter()


@router.get("", response_model=list[ApprovalTaskOut])
def list_approvals(
    tenant_id: str = Query(...),
    status: Optional[str] = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
) -> list[ApprovalTaskOut]:
    query = select(ApprovalTask).where(ApprovalTask.tenant_id == tenant_id).order_by(ApprovalTask.created_at.desc()).limit(limit)
    if status:
        query = query.where(ApprovalTask.status == status.upper())
    tasks = db.scalars(query).all()
    return [
        ApprovalTaskOut(
            id=task.id,
            tenant_id=task.tenant_id,
            module=task.module,
            entity_type=task.entity_type,
            entity_id=task.entity_id,
            requested_by=task.requested_by,
            assigned_to=task.assigned_to,
            status=task.status,
            decision_note=task.decision_note,
            created_at=task.created_at,
        )
        for task in tasks
    ]


@router.get("/{approval_id}", response_model=ApprovalTaskOut)
def get_approval(approval_id: str, db: Session = Depends(get_db)) -> ApprovalTaskOut:
    approval_task = db.get(ApprovalTask, approval_id)
    if approval_task is None:
        raise HTTPException(status_code=404, detail="Approval task not found")
    return ApprovalTaskOut(
        id=approval_task.id,
        tenant_id=approval_task.tenant_id,
        module=approval_task.module,
        entity_type=approval_task.entity_type,
        entity_id=approval_task.entity_id,
        requested_by=approval_task.requested_by,
        assigned_to=approval_task.assigned_to,
        status=approval_task.status,
        decision_note=approval_task.decision_note,
        created_at=approval_task.created_at,
    )


@router.post("/{approval_id}/decide", response_model=ApprovalTaskOut)
def decide_approval(
    approval_id: str,
    payload: ApprovalDecisionRequest,
    db: Session = Depends(get_db),
) -> ApprovalTaskOut:
    approval_task = db.get(ApprovalTask, approval_id)
    if approval_task is None:
        raise HTTPException(status_code=404, detail="Approval task not found")

    status = "APPROVED" if payload.decision.lower() in {"approve", "approved"} else "REJECTED"
    approval_task.status = status
    approval_task.decision_note = payload.note

    if approval_task.entity_type == "quote_draft":
        quote_draft = db.get(QuoteDraft, approval_task.entity_id)
        if quote_draft is not None:
            quote_draft.status = status

    create_audit_event(
        db,
        tenant_id=approval_task.tenant_id,
        actor_type="user",
        actor_id=payload.decided_by,
        action="approval.decided",
        resource_type="approval_task",
        resource_id=approval_task.id,
        payload={"decision": status},
    )
    db.commit()
    db.refresh(approval_task)

    return ApprovalTaskOut(
        id=approval_task.id,
        tenant_id=approval_task.tenant_id,
        module=approval_task.module,
        entity_type=approval_task.entity_type,
        entity_id=approval_task.entity_id,
        requested_by=approval_task.requested_by,
        assigned_to=approval_task.assigned_to,
        status=approval_task.status,
        decision_note=approval_task.decision_note,
        created_at=approval_task.created_at,
    )
