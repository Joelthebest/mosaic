from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.inventory import ForecastRunRequest, InventoryAlertOut, InventoryItemOut
from app.services.audit_service import create_audit_event
from app.services.inventory_service import get_inventory_alerts, get_inventory_items, run_forecast

router = APIRouter()


@router.get("/items", response_model=list[InventoryItemOut])
def list_items(tenant_id: str = Query(...), db: Session = Depends(get_db)) -> list[InventoryItemOut]:
    return get_inventory_items(db, tenant_id)


@router.post("/forecast/run")
def run_forecast_endpoint(payload: ForecastRunRequest, db: Session = Depends(get_db)) -> dict:
    result = run_forecast(db, payload.tenant_id, payload.days)
    create_audit_event(
        db,
        tenant_id=payload.tenant_id,
        actor_type="system",
        actor_id="inventory_forecaster",
        action="inventory.forecast.run",
        resource_type="forecast_run",
        resource_id=result["run_id"],
        payload={"days": payload.days, "items_processed": result["items_processed"]},
    )
    db.commit()
    return result


@router.get("/alerts", response_model=list[InventoryAlertOut])
def list_alerts(tenant_id: str = Query(...), db: Session = Depends(get_db)) -> list[InventoryAlertOut]:
    return get_inventory_alerts(db, tenant_id)
