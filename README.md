# Mosaic Manufacturing AI Platform

Initial implementation scaffold for an SME-focused, cloud SaaS manufacturing AI platform with three core modules:

- Quoting
- Inventory
- Workflow scheduling

## Repository Layout

- `backend/` FastAPI service, domain models, and module APIs.
- `frontend/` Next.js dashboard shell.
- `infra/terraform/` cloud infrastructure baseline.
- `docker-compose.yml` local Postgres + Redis dependencies.

## Quick Start

1. Start local dependencies:

```bash
docker compose up -d
```

2. Run backend:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
alembic upgrade head
python scripts/seed_demo.py
uvicorn app.main:app --reload --port 8000
```

3. Run frontend:

```bash
cd frontend
npm install
npm run dev
```

## MVP Status

This scaffold includes:

- Multi-tenant core entities and audit model.
- API contracts for RFQ ingest/analyze, quote drafting, inventory alerts, schedule recommendations, approvals, chat, and audit events.
- Service-layer stubs that can be replaced with real connectors and model calls.
- Initial dashboard shell to expose module KPIs and entry points.
- Alembic migration baseline and demo seed script.
- RFQ parser that reads uploaded file content (including PDF extraction via `pypdf`) and generates quote-cost inputs.

## Quoting E2E Flow (Current)

1. Ingest RFQ (multipart form):

```bash
curl -X POST http://localhost:8000/v1/rfqs/ingest \
  -F tenant_id=<tenant_id> \
  -F customer_name="Acme Aerospace" \
  -F file=@/path/to/rfq.pdf
```

2. Analyze RFQ:

```bash
curl -X POST http://localhost:8000/v1/rfqs/<rfq_id>/analyze
```

3. Generate quote draft from analyzed items:

```bash
curl -X POST http://localhost:8000/v1/quotes/draft \
  -H "Content-Type: application/json" \
  -d '{"rfq_id":"<rfq_id>","margin_pct":22,"lead_time_days":14,"items":[]}'
```

4. Submit approval:

```bash
curl -X POST http://localhost:8000/v1/quotes/<quote_id>/submit-approval \
  -H "Content-Type: application/json" \
  -d '{"tenant_id":"<tenant_id>","module":"quotes","entity_type":"quote_draft","entity_id":"<quote_id>","requested_by":"<user_id>"}'
```

5. Decide approval:

```bash
curl -X POST http://localhost:8000/v1/approvals/<approval_id>/decide \
  -H "Content-Type: application/json" \
  -d '{"decided_by":"<user_id>","decision":"approve","note":"Looks good."}'
```

One-command local E2E script (ingest -> analyze -> quote -> approval):

```bash
cd /Users/joeldaniel/Downloads/mosaic
./scripts/run_quote_e2e.sh
```

Additional DB-backed list/detail APIs:

- `GET /v1/rfqs?tenant_id=...`
- `GET /v1/rfqs/{rfq_id}`
- `GET /v1/quotes?tenant_id=...`
- `GET /v1/quotes/{quote_id}`
- `GET /v1/approvals?tenant_id=...`
- `GET /v1/approvals/{approval_id}`

## Web Quoting Flow (UI)

1. Start backend + frontend:

```bash
cd /Users/joeldaniel/Downloads/mosaic/backend
source .venv/bin/activate
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

```bash
cd /Users/joeldaniel/Downloads/mosaic/frontend
npm run dev
```

2. Open `http://localhost:3000`.
3. In **Quoting Flow UI**, click **Seed Demo Context** (calls `POST /v1/dev/seed-demo`).
4. Select an RFQ file and click **Run Full Flow**.

## Next Build Priorities

1. Add ingestion connectors (email/CSV/ERP export).
2. Implement retrieval + embedding pipeline.
3. Add real quote costing logic and approval queue persistence.
4. Add forecasting jobs and schedule optimization heuristics.
5. Integrate identity provider and role-based authorization policy checks.

## macOS Swift App

A native SwiftUI macOS client is included in `/Users/joeldaniel/Downloads/MosaicSAAS/macos`.

Run it with:

```bash
cd /Users/joeldaniel/Downloads/MosaicSAAS/macos
MOSAIC_FRONTEND_URL=http://localhost:3000 \
MOSAIC_BACKEND_URL=http://127.0.0.1:8000 \
MOSAIC_TENANT_ID=068b6911-1eb2-42bb-9abd-be0db8dfa92b \
swift run MosaicMacApp
```

Generate Xcode project:

```bash
cd /Users/joeldaniel/Downloads/MosaicSAAS/macos
./scripts/generate_xcodeproj.sh
```

Package release `.app`:

```bash
cd /Users/joeldaniel/Downloads/MosaicSAAS/macos
./scripts/package_app.sh
```
