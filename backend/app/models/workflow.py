from datetime import date

from sqlalchemy import Date, Float, ForeignKey, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.common import IdMixin, TimestampMixin


class WorkCenter(Base, IdMixin, TimestampMixin):
    __tablename__ = "work_centers"

    tenant_id: Mapped[str] = mapped_column(ForeignKey("tenants.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    capacity_hours_per_day: Mapped[float] = mapped_column(Float, nullable=False)
    shift_pattern: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)


class Job(Base, IdMixin, TimestampMixin):
    __tablename__ = "jobs"

    tenant_id: Mapped[str] = mapped_column(ForeignKey("tenants.id"), nullable=False)
    job_no: Mapped[str] = mapped_column(String(120), nullable=False)
    priority: Mapped[int] = mapped_column(Integer, nullable=False, default=3)
    due_date: Mapped[date] = mapped_column(Date, nullable=False)
    est_hours: Mapped[float] = mapped_column(Float, nullable=False)
    required_center_id: Mapped[str] = mapped_column(ForeignKey("work_centers.id"), nullable=False)
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="OPEN")


class ScheduleRecommendation(Base, IdMixin, TimestampMixin):
    __tablename__ = "schedule_recommendations"

    tenant_id: Mapped[str] = mapped_column(ForeignKey("tenants.id"), nullable=False)
    run_date: Mapped[date] = mapped_column(Date, nullable=False)
    recommendation: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    bottlenecks: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="DRAFT")
