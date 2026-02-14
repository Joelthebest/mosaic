from datetime import date, timedelta
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.inventory import InventoryForecast, InventoryItem
from app.schemas.inventory import InventoryAlertOut, InventoryItemOut


def get_inventory_items(db: Session, tenant_id: str) -> list[InventoryItemOut]:
    items = db.scalars(select(InventoryItem).where(InventoryItem.tenant_id == tenant_id)).all()
    return [
        InventoryItemOut(
            sku=item.sku,
            description=item.description,
            on_hand=item.on_hand,
            reorder_point=item.reorder_point,
            lead_time_days=item.lead_time_days,
        )
        for item in items
    ]


def run_forecast(db: Session, tenant_id: str, days: int) -> dict:
    items = db.scalars(select(InventoryItem).where(InventoryItem.tenant_id == tenant_id)).all()
    if not items:
        return {"run_id": f"fr_{uuid4().hex[:10]}", "tenant_id": tenant_id, "days": days, "items_processed": 0}

    run_id = f"fr_{uuid4().hex[:10]}"
    for item in items:
        daily_consumption = max(1.0, item.reorder_point / 30.0)
        for day_offset in range(1, days + 1):
            projected = max(0.0, item.on_hand - (daily_consumption * day_offset))
            risk = min(1.0, max(0.0, 1 - (projected / max(1.0, item.reorder_point))))
            forecast = InventoryForecast(
                item_id=item.id,
                forecast_date=date.today() + timedelta(days=day_offset),
                predicted_on_hand=round(projected, 2),
                stockout_risk_pct=round(risk * 100.0, 2),
            )
            db.add(forecast)
    db.commit()
    return {"run_id": run_id, "tenant_id": tenant_id, "days": days, "items_processed": len(items)}


def get_inventory_alerts(db: Session, tenant_id: str) -> list[InventoryAlertOut]:
    items = db.scalars(select(InventoryItem).where(InventoryItem.tenant_id == tenant_id)).all()
    alerts: list[InventoryAlertOut] = []
    for item in items:
        if item.on_hand > item.reorder_point:
            continue
        daily_consumption = max(1.0, item.reorder_point / 30.0)
        days_to_stockout = max(0, int(item.on_hand / daily_consumption))
        recommended_qty = max(item.reorder_point * 2 - item.on_hand, item.reorder_point)
        confidence = 0.82 if item.lead_time_days <= 14 else 0.74
        alerts.append(
            InventoryAlertOut(
                sku=item.sku,
                on_hand=item.on_hand,
                days_to_stockout=days_to_stockout,
                recommended_order_qty=int(recommended_qty),
                confidence=confidence,
            )
        )
    return alerts
