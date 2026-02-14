from __future__ import annotations

from app.db.session import SessionLocal
from app.services.demo_seed_service import ensure_demo_seed_data


def seed_demo_data() -> None:
    db = SessionLocal()
    try:
        tenant, user = ensure_demo_seed_data(db)
        print(f"Seed complete. tenant_id={tenant.id} user_id={user.id}")
    finally:
        db.close()


if __name__ == "__main__":
    seed_demo_data()
