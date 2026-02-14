from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.workflow import Bottleneck, ScheduleRecommendationOut, ScheduleRunRequest
from app.services.audit_service import create_audit_event
from app.services.workflow_service import list_latest_bottlenecks, run_schedule

router = APIRouter()


@router.post("/schedule/run", response_model=ScheduleRecommendationOut)
def run_schedule_endpoint(payload: ScheduleRunRequest, db: Session = Depends(get_db)) -> ScheduleRecommendationOut:
    recommendation = run_schedule(db, payload.tenant_id, payload.run_date, payload.horizon_days)
    create_audit_event(
        db,
        tenant_id=payload.tenant_id,
        actor_type="system",
        actor_id="workflow_scheduler",
        action="workflow.schedule.generated",
        resource_type="schedule_recommendation",
        resource_id=f"{payload.run_date.isoformat()}",
        payload={"jobs": len(recommendation.jobs), "bottlenecks": len(recommendation.bottlenecks)},
    )
    db.commit()
    return recommendation


@router.get("/bottlenecks", response_model=list[Bottleneck])
def list_bottlenecks(tenant_id: str = Query(...), db: Session = Depends(get_db)) -> list[Bottleneck]:
    return list_latest_bottlenecks(db, tenant_id)
