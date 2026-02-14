from pydantic import BaseModel, Field


class InventoryItemOut(BaseModel):
    sku: str
    description: str
    on_hand: int
    reorder_point: int
    lead_time_days: int


class ForecastRunRequest(BaseModel):
    tenant_id: str
    days: int = Field(default=30, ge=7, le=90)


class InventoryAlertOut(BaseModel):
    sku: str
    on_hand: int
    days_to_stockout: int
    recommended_order_qty: int
    confidence: float

