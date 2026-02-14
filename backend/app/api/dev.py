from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.dev import DemoSeedResponse
from app.services.demo_seed_service import ensure_demo_seed_data

router = APIRouter()


@router.post("/seed-demo", response_model=DemoSeedResponse)
def seed_demo_endpoint(db: Session = Depends(get_db)) -> DemoSeedResponse:
    tenant, user = ensure_demo_seed_data(db)
    return DemoSeedResponse(
        tenant_id=tenant.id,
        tenant_name=tenant.name,
        user_id=user.id,
        user_email=user.email,
    )
