from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.audit import AuditEvent


def create_audit_event(
    db: Session,
    *,
    tenant_id: str,
    actor_type: str,
    actor_id: str,
    action: str,
    resource_type: str,
    resource_id: str,
    payload: Optional[dict] = None,
) -> AuditEvent:
    event = AuditEvent(
        tenant_id=tenant_id,
        actor_type=actor_type,
        actor_id=actor_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        payload=payload or {},
    )
    db.add(event)
    db.flush()
    return event


def list_audit_events(db: Session, tenant_id: Optional[str], limit: int = 100) -> list[dict]:
    query = select(AuditEvent).order_by(AuditEvent.created_at.desc()).limit(limit)
    if tenant_id:
        query = query.where(AuditEvent.tenant_id == tenant_id)

    events = db.scalars(query).all()
    return [
        {
            "id": event.id,
            "tenant_id": event.tenant_id,
            "actor_type": event.actor_type,
            "actor_id": event.actor_id,
            "action": event.action,
            "resource_type": event.resource_type,
            "resource_id": event.resource_id,
            "payload": event.payload,
            "created_at": event.created_at.isoformat(),
        }
        for event in events
    ]
