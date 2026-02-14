from typing import Optional

from sqlalchemy import Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.common import IdMixin, TimestampMixin


class RFQ(Base, IdMixin, TimestampMixin):
    __tablename__ = "rfqs"

    tenant_id: Mapped[str] = mapped_column(ForeignKey("tenants.id"), nullable=False)
    customer_name: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="INGESTED")
    source_email_id: Mapped[Optional[str]] = mapped_column(String(255))
    source_filename: Mapped[Optional[str]] = mapped_column(String(255))
    source_text: Mapped[Optional[str]] = mapped_column(Text)


class RFQItem(Base, IdMixin, TimestampMixin):
    __tablename__ = "rfq_items"

    rfq_id: Mapped[str] = mapped_column(ForeignKey("rfqs.id"), nullable=False)
    part_no: Mapped[str] = mapped_column(String(120), nullable=False)
    material: Mapped[str] = mapped_column(String(120), nullable=False)
    qty: Mapped[int] = mapped_column(Integer, nullable=False)
    tolerance_notes: Mapped[Optional[str]] = mapped_column(Text)
    drawing_doc_id: Mapped[Optional[str]] = mapped_column(String(255))


class QuoteDraft(Base, IdMixin, TimestampMixin):
    __tablename__ = "quote_drafts"

    rfq_id: Mapped[str] = mapped_column(ForeignKey("rfqs.id"), nullable=False)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    subtotal: Mapped[float] = mapped_column(Float, nullable=False)
    margin_pct: Mapped[float] = mapped_column(Float, nullable=False)
    lead_time_days: Mapped[int] = mapped_column(Integer, nullable=False)
    assumptions: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="PENDING_APPROVAL")


class QuoteLine(Base, IdMixin, TimestampMixin):
    __tablename__ = "quote_lines"

    quote_draft_id: Mapped[str] = mapped_column(ForeignKey("quote_drafts.id"), nullable=False)
    part_no: Mapped[str] = mapped_column(String(120), nullable=False)
    est_hours: Mapped[float] = mapped_column(Float, nullable=False)
    machine_type: Mapped[str] = mapped_column(String(120), nullable=False)
    material_cost: Mapped[float] = mapped_column(Float, nullable=False)
    labor_cost: Mapped[float] = mapped_column(Float, nullable=False)
    risk_factor: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)
