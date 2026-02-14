from datetime import datetime

from pydantic import BaseModel, Field


class QuoteItemInput(BaseModel):
    part_no: str
    material: str
    qty: int = Field(ge=1)
    est_hours: float = Field(ge=0.0)
    machine_type: str
    material_cost: float = Field(ge=0.0)
    labor_cost: float = Field(ge=0.0)


class QuoteDraftCreate(BaseModel):
    rfq_id: str
    margin_pct: float = Field(default=22.0, ge=0.0, le=100.0)
    lead_time_days: int = Field(default=14, ge=1)
    items: list[QuoteItemInput] = Field(default_factory=list)


class QuoteLineOut(BaseModel):
    part_no: str
    est_hours: float
    machine_type: str
    material_cost: float
    labor_cost: float
    risk_factor: float


class QuoteDraftOut(BaseModel):
    id: str
    rfq_id: str
    subtotal: float
    margin_pct: float
    lead_time_days: int
    assumptions: list[str]
    status: str
    lines: list[QuoteLineOut]


class QuoteSummaryResponse(BaseModel):
    id: str
    rfq_id: str
    tenant_id: str
    customer_name: str
    subtotal: float
    margin_pct: float
    status: str
    created_at: datetime
