from collections import defaultdict
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.workflow import Job, ScheduleRecommendation, WorkCenter
from app.schemas.workflow import Bottleneck, ScheduleRecommendationOut, ScheduledJob


def run_schedule(db: Session, tenant_id: str, run_date: date, horizon_days: int) -> ScheduleRecommendationOut:
    work_centers = db.scalars(select(WorkCenter).where(WorkCenter.tenant_id == tenant_id)).all()
    jobs = db.scalars(select(Job).where(Job.tenant_id == tenant_id, Job.status == "OPEN")).all()

    center_by_id = {center.id: center for center in work_centers}
    center_load = defaultdict(float)
    scheduled_jobs: list[ScheduledJob] = []

    ordered_jobs = sorted(jobs, key=lambda job: (job.priority, job.due_date))
    for job in ordered_jobs:
        center = center_by_id.get(job.required_center_id)
        if center is None:
            continue
        start_hour = 8 + int(center_load[center.name])
        scheduled_jobs.append(ScheduledJob(job_no=job.job_no, center=center.name, start=f"{start_hour:02d}:00"))
        center_load[center.name] += job.est_hours

    bottlenecks: list[Bottleneck] = []
    for center in work_centers:
        total_capacity = center.capacity_hours_per_day * horizon_days
        overload = round(center_load[center.name] - total_capacity, 2)
        if overload > 0:
            bottlenecks.append(Bottleneck(center=center.name, overload_hours=overload))

    recommendation_payload = [job.model_dump() for job in scheduled_jobs]
    bottleneck_payload = [entry.model_dump() for entry in bottlenecks]
    recommendation_row = ScheduleRecommendation(
        tenant_id=tenant_id,
        run_date=run_date,
        recommendation={"jobs": recommendation_payload},
        bottlenecks={"entries": bottleneck_payload},
        status="GENERATED",
    )
    db.add(recommendation_row)
    db.commit()

    return ScheduleRecommendationOut(date=run_date, jobs=scheduled_jobs, bottlenecks=bottlenecks)


def list_latest_bottlenecks(db: Session, tenant_id: str) -> list[Bottleneck]:
    recommendation = db.scalars(
        select(ScheduleRecommendation)
        .where(ScheduleRecommendation.tenant_id == tenant_id)
        .order_by(ScheduleRecommendation.created_at.desc())
    ).first()
    if recommendation is None:
        return []
    entries = recommendation.bottlenecks.get("entries", [])
    return [Bottleneck(**entry) for entry in entries]
