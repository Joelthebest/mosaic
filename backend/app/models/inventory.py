from datetime import date
from typing import Optional

from sqlalchemy import Date, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.common import IdMixin, TimestampMixin


class InventoryItem(Base, IdMixin, TimestampMixin):
    __tablename__ = "inventory_items"

    tenant_id: Mapped[str] = mapped_column(ForeignKey("tenants.id"), nullable=False)
    sku: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    on_hand: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    reorder_point: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    lead_time_days: Mapped[int] = mapped_column(Integer, nullable=False, default=14)
    unit_cost: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    supplier_id: Mapped[Optional[str]] = mapped_column(String(120))


class InventoryForecast(Base, IdMixin, TimestampMixin):
    __tablename__ = "inventory_forecasts"

    item_id: Mapped[str] = mapped_column(ForeignKey("inventory_items.id"), nullable=False)
    forecast_date: Mapped[date] = mapped_column(Date, nullable=False)
    predicted_on_hand: Mapped[float] = mapped_column(Float, nullable=False)
    stockout_risk_pct: Mapped[float] = mapped_column(Float, nullable=False)
