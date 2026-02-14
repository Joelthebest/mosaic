from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.rfqs import RFQAnalyzeResponse, RFQDetailResponse, RFQIngestResponse, RFQSummaryResponse
from app.services.audit_service import create_audit_event
from app.services.rfq_parser_service import extract_text_from_upload
from app.services.rfq_service import analyze_rfq, get_rfq_detail, ingest_rfq, list_rfqs

router = APIRouter()


@router.post("/ingest", response_model=RFQIngestResponse)
async def ingest_rfq_endpoint(
    tenant_id: str = Form(...),
    customer_name: str = Form(...),
    source_email_id: Optional[str] = Form(default=None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> RFQIngestResponse:
    file_bytes = await file.read()
    source_text = extract_text_from_upload(file_bytes, file.filename or "uploaded-rfq", file.content_type)
    rfq = ingest_rfq(
        db,
        tenant_id=tenant_id,
        customer_name=customer_name,
        source_email_id=source_email_id,
        source_filename=file.filename,
        source_text=source_text,
    )
    create_audit_event(
        db,
        tenant_id=tenant_id,
        actor_type="user",
        actor_id="system",
        action="rfq.ingested",
        resource_type="rfq",
        resource_id=rfq.id,
        payload={"filename": file.filename},
    )
    db.commit()
    return RFQIngestResponse(id=rfq.id, status=rfq.status)


@router.post("/{rfq_id}/analyze", response_model=RFQAnalyzeResponse)
def analyze_rfq_endpoint(rfq_id: str, db: Session = Depends(get_db)) -> RFQAnalyzeResponse:
    try:
        rfq, extracted_parts = analyze_rfq(db, rfq_id=rfq_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    create_audit_event(
        db,
        tenant_id=rfq.tenant_id,
        actor_type="system",
        actor_id="rfq_analyzer",
        action="rfq.analyzed",
        resource_type="rfq",
        resource_id=rfq.id,
        payload={"parts": [item.model_dump() for item in extracted_parts]},
    )
    db.commit()
    return RFQAnalyzeResponse(
        rfq_id=rfq.id,
        status=rfq.status,
        extracted_parts=extracted_parts,
    )


@router.get("", response_model=list[RFQSummaryResponse])
def list_rfqs_endpoint(
    tenant_id: str = Query(...),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
) -> list[RFQSummaryResponse]:
    return list_rfqs(db, tenant_id=tenant_id, limit=limit)


@router.get("/{rfq_id}", response_model=RFQDetailResponse)
def get_rfq_endpoint(rfq_id: str, db: Session = Depends(get_db)) -> RFQDetailResponse:
    try:
        return get_rfq_detail(db, rfq_id=rfq_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
