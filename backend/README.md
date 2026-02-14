# Backend Service

FastAPI service for the Mosaic manufacturing AI platform.

## Run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
alembic upgrade head
python scripts/seed_demo.py
uvicorn app.main:app --reload --port 8000
```

## Migrations

```bash
alembic upgrade head
```

## Seed Demo Data

```bash
python scripts/seed_demo.py
```

## Main API Groups

- `GET /healthz`
- `POST /v1/rfqs/ingest`
- `POST /v1/rfqs/{id}/analyze`
- `GET /v1/rfqs?tenant_id=...`
- `GET /v1/rfqs/{id}`
- `POST /v1/quotes/draft`
- `GET /v1/quotes?tenant_id=...`
- `GET /v1/quotes/{id}`
- `POST /v1/quotes/{id}/submit-approval`
- `GET /v1/approvals?tenant_id=...`
- `GET /v1/approvals/{id}`
- `POST /v1/approvals/{id}/decide`
- `GET /v1/inventory/items`
- `POST /v1/inventory/forecast/run`
- `GET /v1/inventory/alerts`
- `POST /v1/workflow/schedule/run`
- `GET /v1/workflow/bottlenecks`
- `POST /v1/chat/query`
- `GET /v1/audit-events`
