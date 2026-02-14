#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND_DIR="$ROOT_DIR/backend"
BACKEND_URL="${BACKEND_URL:-http://localhost:8000}"
RFQ_FILE="${RFQ_FILE:-}"
UVICORN_PID=""
TMP_RFQ_FILE=""

log() {
  printf '[quote-e2e] %s\n' "$*"
}

require_cmd() {
  if ! command -v "$1" >/dev/null 2>&1; then
    printf 'Missing required command: %s\n' "$1" >&2
    exit 1
  fi
}

cleanup() {
  if [[ -n "$UVICORN_PID" ]]; then
    log "Stopping temporary backend process ($UVICORN_PID)"
    kill "$UVICORN_PID" >/dev/null 2>&1 || true
    wait "$UVICORN_PID" 2>/dev/null || true
  fi
  if [[ -n "$TMP_RFQ_FILE" && -f "$TMP_RFQ_FILE" ]]; then
    rm -f "$TMP_RFQ_FILE"
  fi
}

extract_json_field() {
  local json_payload="$1"
  local field="$2"
  python3 - "$json_payload" "$field" <<'PY'
import json
import sys

payload = sys.argv[1]
field = sys.argv[2]
data = json.loads(payload)
value = data[field]
print(value)
PY
}

wait_for_health() {
  local retries=30
  local sleep_seconds=1
  for _ in $(seq 1 "$retries"); do
    if curl -fsS "$BACKEND_URL/healthz" >/dev/null 2>&1; then
      return 0
    fi
    sleep "$sleep_seconds"
  done
  return 1
}

wait_for_migrations() {
  local retries=30
  local sleep_seconds=1
  for _ in $(seq 1 "$retries"); do
    if (cd "$BACKEND_DIR" && alembic upgrade head >/dev/null 2>&1); then
      return 0
    fi
    sleep "$sleep_seconds"
  done
  return 1
}

trap cleanup EXIT

require_cmd curl
require_cmd python3

if [[ ! -d "$BACKEND_DIR/.venv" ]]; then
  log "Creating backend virtualenv"
  python3 -m venv "$BACKEND_DIR/.venv"
fi

# shellcheck disable=SC1091
source "$BACKEND_DIR/.venv/bin/activate"

log "Installing backend dependencies"
if ! (cd "$BACKEND_DIR" && pip install -e '.[dev]' >/dev/null 2>&1); then
  log "Editable install unavailable in this pip version; using standard install"
  (cd "$BACKEND_DIR" && pip install '.[dev]' >/dev/null)
fi

log "Applying migrations"
if ! wait_for_migrations; then
  printf 'Failed to apply migrations. If you are using Postgres, start it first (for example: docker compose up -d).\n' >&2
  exit 1
fi

log "Seeding demo data"
SEED_OUT="$(cd "$BACKEND_DIR" && python scripts/seed_demo.py)"
printf '%s\n' "$SEED_OUT"
TENANT_ID="$(printf '%s\n' "$SEED_OUT" | sed -n 's/.*tenant_id=\([^ ]*\).*/\1/p')"
USER_ID="$(printf '%s\n' "$SEED_OUT" | sed -n 's/.*user_id=\([^ ]*\).*/\1/p')"

if [[ -z "$TENANT_ID" || -z "$USER_ID" ]]; then
  printf 'Failed to parse tenant_id/user_id from seed output.\n' >&2
  exit 1
fi

if ! curl -fsS "$BACKEND_URL/healthz" >/dev/null 2>&1; then
  log "Backend is not running on $BACKEND_URL. Starting temporary uvicorn."
  (
    cd "$BACKEND_DIR"
    uvicorn app.main:app --host 0.0.0.0 --port 8000 >/tmp/mosaic_uvicorn.log 2>&1
  ) &
  UVICORN_PID="$!"
  if ! wait_for_health; then
    printf 'Backend failed to start. See /tmp/mosaic_uvicorn.log\n' >&2
    exit 1
  fi
fi

if [[ -n "$RFQ_FILE" ]]; then
  if [[ ! -f "$RFQ_FILE" ]]; then
    printf 'RFQ_FILE does not exist: %s\n' "$RFQ_FILE" >&2
    exit 1
  fi
  RFQ_PATH="$RFQ_FILE"
else
  TMP_RFQ_FILE="$(mktemp -t mosaic-rfq)"
  cat >"$TMP_RFQ_FILE" <<'EOF'
PART: P-1001 MATERIAL: ALUMINUM 6061 QTY: 20 TOL: 0.05 mm
PART: P-2002 MATERIAL: TITANIUM QTY: 5 TOL: 0.02 mm
PROCESS: 5-axis machining and anodize
EOF
  RFQ_PATH="$TMP_RFQ_FILE"
fi

log "Ingesting RFQ ($RFQ_PATH)"
RFQ_RESP="$(curl -sS -X POST "$BACKEND_URL/v1/rfqs/ingest" \
  -F tenant_id="$TENANT_ID" \
  -F customer_name="Acme Aerospace" \
  -F file=@"$RFQ_PATH")"
RFQ_ID="$(extract_json_field "$RFQ_RESP" "id")"

log "Analyzing RFQ ($RFQ_ID)"
ANALYZE_RESP="$(curl -sS -X POST "$BACKEND_URL/v1/rfqs/$RFQ_ID/analyze")"
PART_COUNT="$(python3 - "$ANALYZE_RESP" <<'PY'
import json
import sys

payload = json.loads(sys.argv[1])
print(len(payload.get("extracted_parts", [])))
PY
)"

log "Generating quote draft"
QUOTE_RESP="$(curl -sS -X POST "$BACKEND_URL/v1/quotes/draft" \
  -H "Content-Type: application/json" \
  -d "{\"rfq_id\":\"$RFQ_ID\",\"margin_pct\":22,\"lead_time_days\":14,\"items\":[]}")"
QUOTE_ID="$(extract_json_field "$QUOTE_RESP" "id")"

log "Submitting quote for approval"
APPROVAL_RESP="$(curl -sS -X POST "$BACKEND_URL/v1/quotes/$QUOTE_ID/submit-approval" \
  -H "Content-Type: application/json" \
  -d "{\"tenant_id\":\"$TENANT_ID\",\"module\":\"quotes\",\"entity_type\":\"quote_draft\",\"entity_id\":\"$QUOTE_ID\",\"requested_by\":\"$USER_ID\",\"assigned_to\":\"$USER_ID\"}")"
APPROVAL_ID="$(extract_json_field "$APPROVAL_RESP" "id")"

log "Approving quote"
DECISION_RESP="$(curl -sS -X POST "$BACKEND_URL/v1/approvals/$APPROVAL_ID/decide" \
  -H "Content-Type: application/json" \
  -d "{\"decided_by\":\"$USER_ID\",\"decision\":\"approve\",\"note\":\"Approved by e2e script\"}")"
FINAL_STATUS="$(extract_json_field "$DECISION_RESP" "status")"

if [[ "$FINAL_STATUS" != "APPROVED" ]]; then
  printf 'Unexpected approval status: %s\n' "$FINAL_STATUS" >&2
  exit 1
fi

log "Fetching final quote"
FINAL_QUOTE="$(curl -sS "$BACKEND_URL/v1/quotes/$QUOTE_ID")"
LINE_COUNT="$(python3 - "$FINAL_QUOTE" <<'PY'
import json
import sys

payload = json.loads(sys.argv[1])
print(len(payload.get("lines", [])))
PY
)"

printf '\nE2E SUCCESS\n'
printf 'tenant_id: %s\n' "$TENANT_ID"
printf 'user_id: %s\n' "$USER_ID"
printf 'rfq_id: %s\n' "$RFQ_ID"
printf 'quote_id: %s\n' "$QUOTE_ID"
printf 'approval_id: %s\n' "$APPROVAL_ID"
printf 'extracted_parts: %s\n' "$PART_COUNT"
printf 'quote_lines: %s\n' "$LINE_COUNT"
printf 'final_quote_status: %s\n\n' "$FINAL_STATUS"

printf 'Final quote JSON:\n'
printf '%s\n' "$FINAL_QUOTE" | python3 -m json.tool
