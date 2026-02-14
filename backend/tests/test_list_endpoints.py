from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models.tenant import Tenant
from app.models.user import Membership, User


def test_db_backed_list_endpoints() -> None:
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
    tenant = Tenant(name="List Endpoint Tenant", plan="starter")
    user = User(email="lists@example.com", auth_provider_id="test_user")
    db.add_all([tenant, user])
    db.flush()
    db.add(Membership(user_id=user.id, tenant_id=tenant.id, role="owner"))
    db.commit()
    tenant_id = tenant.id
    user_id = user.id
    db.close()

    ingest = client.post(
        "/v1/rfqs/ingest",
        data={"tenant_id": tenant_id, "customer_name": "Contoso"},
        files={"file": ("rfq.txt", b"PART: P-3001 MATERIAL: STEEL QTY: 12", "text/plain")},
    )
    assert ingest.status_code == 200
    rfq_id = ingest.json()["id"]

    analyze = client.post(f"/v1/rfqs/{rfq_id}/analyze")
    assert analyze.status_code == 200

    draft = client.post(
        "/v1/quotes/draft",
        json={"rfq_id": rfq_id, "margin_pct": 24, "lead_time_days": 10, "items": []},
    )
    assert draft.status_code == 200
    quote_id = draft.json()["id"]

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

    rfq_list = client.get(f"/v1/rfqs?tenant_id={tenant_id}")
    assert rfq_list.status_code == 200
    assert len(rfq_list.json()) == 1
    assert rfq_list.json()[0]["id"] == rfq_id

    rfq_detail = client.get(f"/v1/rfqs/{rfq_id}")
    assert rfq_detail.status_code == 200
    assert rfq_detail.json()["customer_name"] == "Contoso"
    assert len(rfq_detail.json()["extracted_parts"]) == 1

    quote_list = client.get(f"/v1/quotes?tenant_id={tenant_id}")
    assert quote_list.status_code == 200
    assert len(quote_list.json()) == 1
    assert quote_list.json()[0]["id"] == quote_id

    quote_detail = client.get(f"/v1/quotes/{quote_id}")
    assert quote_detail.status_code == 200
    assert quote_detail.json()["rfq_id"] == rfq_id

    approval_list = client.get(f"/v1/approvals?tenant_id={tenant_id}")
    assert approval_list.status_code == 200
    assert len(approval_list.json()) == 1
    assert approval_list.json()[0]["id"] == approval_id

    approval_detail = client.get(f"/v1/approvals/{approval_id}")
    assert approval_detail.status_code == 200
    assert approval_detail.json()["entity_id"] == quote_id

    app.dependency_overrides.clear()
