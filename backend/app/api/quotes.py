from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.approvals import ApprovalTask
from app.models.rfq import RFQ, QuoteDraft
from app.schemas.approvals import ApprovalTaskOut, SubmitApprovalRequest
from app.schemas.quotes import QuoteDraftCreate, QuoteDraftOut, QuoteSummaryResponse
from app.services.audit_service import create_audit_event
from app.services.quote_service import generate_quote_draft, get_quote_draft, list_quote_drafts

router = APIRouter()


@router.post("/draft", response_model=QuoteDraftOut)
def draft_quote(payload: QuoteDraftCreate, db: Session = Depends(get_db)) -> QuoteDraftOut:
    try:
        draft = generate_quote_draft(db, payload)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    tenant_id = "unknown"
    quote_row = db.get(QuoteDraft, draft.id)
    if quote_row is not None:
        rfq = db.get(RFQ, quote_row.rfq_id)
        if rfq is not None:
            tenant_id = rfq.tenant_id
    create_audit_event(
        db,
        tenant_id=tenant_id,
        actor_type="user",
        actor_id="system",
        action="quote.draft.created",
        resource_type="quote_draft",
        resource_id=draft.id,
        payload={"rfq_id": draft.rfq_id, "line_count": len(draft.lines)},
    )
    db.commit()
    return draft


@router.get("", response_model=list[QuoteSummaryResponse])
def list_quotes_endpoint(
    tenant_id: str = Query(...),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
) -> list[QuoteSummaryResponse]:
    return list_quote_drafts(db, tenant_id, limit)


@router.get("/{quote_id}", response_model=QuoteDraftOut)
def get_quote_endpoint(quote_id: str, db: Session = Depends(get_db)) -> QuoteDraftOut:
    try:
        return get_quote_draft(db, quote_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@router.post("/{quote_id}/submit-approval", response_model=ApprovalTaskOut)
def submit_quote_approval(
    quote_id: str,
    payload: SubmitApprovalRequest,
    db: Session = Depends(get_db),
) -> ApprovalTaskOut:
    task = ApprovalTask(
        tenant_id=payload.tenant_id,
        module=payload.module,
        entity_type=payload.entity_type,
        entity_id=quote_id,
        requested_by=payload.requested_by,
        assigned_to=payload.assigned_to,
        status="OPEN",
    )
    db.add(task)
    db.flush()
    create_audit_event(
        db,
        tenant_id=payload.tenant_id,
        actor_type="user",
        actor_id=payload.requested_by,
        action="approval.requested",
        resource_type="approval_task",
        resource_id=task.id,
        payload={"module": payload.module, "entity_type": payload.entity_type, "entity_id": quote_id},
    )
    db.commit()
    db.refresh(task)
    return ApprovalTaskOut(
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
