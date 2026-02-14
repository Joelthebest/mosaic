from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class RFQIngestResponse(BaseModel):
    id: str
    status: str


class ExtractedPart(BaseModel):
    part_no: str
    material: str
    qty: int = Field(ge=1)
    tolerance_notes: Optional[str] = None


class RFQAnalyzeResponse(BaseModel):
    rfq_id: str
    status: str
    extracted_parts: list[ExtractedPart]


class RFQSummaryResponse(BaseModel):
    id: str
    tenant_id: str
    customer_name: str
    status: str
    source_filename: Optional[str] = None
    item_count: int = 0
    created_at: datetime


class RFQDetailResponse(BaseModel):
    id: str
    tenant_id: str
    customer_name: str
    status: str
    source_filename: Optional[str] = None
    source_email_id: Optional[str] = None
    created_at: datetime
    extracted_parts: list[ExtractedPart]
