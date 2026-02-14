from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models.rfq import QuoteDraft
from app.models.tenant import Tenant
from app.models.user import Membership, User


def test_quote_flow_end_to_end() -> None:
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    testing_session_local = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = testing_session_local()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)

    db = testing_session_local()
    tenant = Tenant(name="Demo Tenant", plan="starter")
    user = User(email="owner@example.com", auth_provider_id="test_owner")
    db.add_all([tenant, user])
    db.flush()
    db.add(Membership(user_id=user.id, tenant_id=tenant.id, role="owner"))
    db.commit()
    tenant_id = tenant.id
    user_id = user.id
    db.close()

    ingest = client.post(
        "/v1/rfqs/ingest",
        data={"tenant_id": tenant_id, "customer_name": "Acme"},
        files={
            "file": (
                "rfq.txt",
                (
                    b"PART: P-1001 MATERIAL: ALUMINUM 6061 QTY: 20 TOL: 0.05 mm\n"
                    b"PART: P-2002 MATERIAL: TITANIUM QTY: 5 TOL: 0.02 mm\n"
                    b"PROCESS: 5-axis machining and anodize"
                ),
                "text/plain",
            )
        },
    )
    assert ingest.status_code == 200
    rfq_id = ingest.json()["id"]

    analyze = client.post(f"/v1/rfqs/{rfq_id}/analyze")
    assert analyze.status_code == 200
    extracted_parts = analyze.json()["extracted_parts"]
    assert len(extracted_parts) == 2
    assert extracted_parts[0]["part_no"] == "P-1001"
    assert extracted_parts[1]["material"].lower().startswith("titanium")

    draft = client.post(
        "/v1/quotes/draft",
        json={"rfq_id": rfq_id, "margin_pct": 22, "lead_time_days": 14, "items": []},
    )
    assert draft.status_code == 200
    quote_id = draft.json()["id"]
    assert draft.json()["status"] == "PENDING_APPROVAL"
    assert len(draft.json()["lines"]) == 2
    assert any("5-Axis" in line["machine_type"] for line in draft.json()["lines"])

    submit = client.post(
        f"/v1/quotes/{quote_id}/submit-approval",
        json={
            "tenant_id": tenant_id,
            "module": "quotes",
            "entity_type": "quote_draft",
            "entity_id": quote_id,
            "requested_by": user_id,
            "assigned_to": user_id,
        },
    )
    assert submit.status_code == 200
    approval_id = submit.json()["id"]

    decision = client.post(
        f"/v1/approvals/{approval_id}/decide",
        json={"decided_by": user_id, "decision": "approve", "note": "Approved"},
    )
    assert decision.status_code == 200
    assert decision.json()["status"] == "APPROVED"

    db = testing_session_local()
    quote_row = db.get(QuoteDraft, quote_id)
    assert quote_row is not None
    assert quote_row.status == "APPROVED"
    db.close()
    app.dependency_overrides.clear()
