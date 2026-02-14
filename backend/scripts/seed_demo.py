from __future__ import annotations

from datetime import date, timedelta

from sqlalchemy import select

from app.db.session import SessionLocal
from app.models.inventory import InventoryItem
from app.models.tenant import Tenant
from app.models.user import Membership, User
from app.models.workflow import Job, WorkCenter


def seed_demo_data() -> None:
    db = SessionLocal()
    try:
        tenant = db.scalars(select(Tenant).where(Tenant.name == "Demo Manufacturing")).first()
        if tenant is None:
            tenant = Tenant(name="Demo Manufacturing", plan="starter")
            db.add(tenant)
            db.flush()

        user = db.scalars(select(User).where(User.email == "owner@demo-mfg.com")).first()
        if user is None:
            user = User(email="owner@demo-mfg.com", auth_provider_id="seed_owner")
            db.add(user)
            db.flush()

        membership = db.scalars(
            select(Membership).where(Membership.user_id == user.id, Membership.tenant_id == tenant.id)
        ).first()
        if membership is None:
            db.add(Membership(user_id=user.id, tenant_id=tenant.id, role="owner"))

        existing_item = db.scalars(select(InventoryItem).where(InventoryItem.tenant_id == tenant.id)).first()
        if existing_item is None:
            db.add_all(
                [
                    InventoryItem(
                        tenant_id=tenant.id,
                        sku="AL-PLATE-10MM",
                        description="Aluminum plate 10mm",
                        on_hand=48,
                        reorder_point=75,
                        lead_time_days=14,
                        unit_cost=23.5,
                    ),
                    InventoryItem(
                        tenant_id=tenant.id,
                        sku="SS-BAR-304",
                        description="Stainless bar 304",
                        on_hand=180,
                        reorder_point=120,
                        lead_time_days=10,
                        unit_cost=12.2,
                    ),
                ]
            )

        centers = db.scalars(select(WorkCenter).where(WorkCenter.tenant_id == tenant.id)).all()
        if not centers:
            cnc = WorkCenter(tenant_id=tenant.id, name="CNC-2", capacity_hours_per_day=8, shift_pattern={"shift": "day"})
            laser = WorkCenter(
                tenant_id=tenant.id, name="Laser-1", capacity_hours_per_day=8, shift_pattern={"shift": "day"}
            )
            db.add_all([cnc, laser])
            db.flush()
            db.add_all(
                [
                    Job(
                        tenant_id=tenant.id,
                        job_no="J-2041",
                        priority=1,
                        due_date=date.today() + timedelta(days=2),
                        est_hours=5.0,
                        required_center_id=cnc.id,
                        status="OPEN",
                    ),
                    Job(
                        tenant_id=tenant.id,
                        job_no="J-2048",
                        priority=2,
                        due_date=date.today() + timedelta(days=1),
                        est_hours=10.0,
                        required_center_id=laser.id,
                        status="OPEN",
                    ),
                ]
            )

        db.commit()
        print(f"Seed complete. tenant_id={tenant.id} user_id={user.id}")
    finally:
        db.close()


if __name__ == "__main__":
    seed_demo_data()
