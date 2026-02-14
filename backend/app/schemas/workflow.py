from datetime import date

from pydantic import BaseModel, Field


class ScheduleRunRequest(BaseModel):
    tenant_id: str
    run_date: date
    horizon_days: int = Field(default=1, ge=1, le=14)


class ScheduledJob(BaseModel):
    job_no: str
    center: str
    start: str


class Bottleneck(BaseModel):
    center: str
    overload_hours: float


class ScheduleRecommendationOut(BaseModel):
    date: date
    jobs: list[ScheduledJob]
    bottlenecks: list[Bottleneck]

