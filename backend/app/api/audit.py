from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.audit_service import list_audit_events

router = APIRouter()


@router.get("/audit-events")
def get_audit_events(
    tenant_id: Optional[str] = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
) -> list[dict]:
    return list_audit_events(db, tenant_id, limit)
