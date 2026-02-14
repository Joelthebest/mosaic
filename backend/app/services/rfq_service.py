from typing import Dict, List, Optional, Tuple

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.rfq import RFQ, RFQItem
from app.schemas.rfqs import ExtractedPart, RFQDetailResponse, RFQSummaryResponse
from app.services.rfq_parser_service import parse_parts_from_text


def ingest_rfq(
    db: Session,
    *,
    tenant_id: str,
    customer_name: str,
    source_email_id: Optional[str],
    source_filename: Optional[str],
    source_text: Optional[str],
) -> RFQ:
    rfq = RFQ(
        tenant_id=tenant_id,
        customer_name=customer_name,
        source_email_id=source_email_id,
        source_filename=source_filename,
        source_text=source_text,
        status="INGESTED",
    )
    db.add(rfq)
    db.commit()
    db.refresh(rfq)
    return rfq


def analyze_rfq(db: Session, *, rfq_id: str) -> Tuple[RFQ, List[ExtractedPart]]:
    rfq = db.get(RFQ, rfq_id)
    if rfq is None:
        raise ValueError("RFQ not found")

    existing_items = db.scalars(select(RFQItem).where(RFQItem.rfq_id == rfq.id)).all()
    if not existing_items:
        source_text = rfq.source_text or ""
        parsed_parts = parse_parts_from_text(source_text)
        new_items = [
            RFQItem(
                rfq_id=rfq.id,
                part_no=item.part_no,
                material=item.material,
                qty=item.qty,
                tolerance_notes=item.tolerance_notes,
            )
            for item in parsed_parts
        ]
        db.add_all(new_items)
        db.flush()
        existing_items = new_items

    rfq.status = "ANALYZED"
    db.commit()
    db.refresh(rfq)

    extracted = [
        ExtractedPart(
            part_no=item.part_no,
            material=item.material,
            qty=item.qty,
            tolerance_notes=item.tolerance_notes,
        )
        for item in existing_items
    ]
    return rfq, extracted


def list_rfqs(db: Session, *, tenant_id: str, limit: int) -> List[RFQSummaryResponse]:
    rfqs = db.scalars(
        select(RFQ).where(RFQ.tenant_id == tenant_id).order_by(RFQ.created_at.desc()).limit(limit)
    ).all()

    item_counts = _rfq_item_counts(db, [rfq.id for rfq in rfqs])
    return [
        RFQSummaryResponse(
            id=rfq.id,
            tenant_id=rfq.tenant_id,
            customer_name=rfq.customer_name,
            status=rfq.status,
            source_filename=rfq.source_filename,
            item_count=item_counts.get(rfq.id, 0),
            created_at=rfq.created_at,
        )
        for rfq in rfqs
    ]


def get_rfq_detail(db: Session, *, rfq_id: str) -> RFQDetailResponse:
    rfq = db.get(RFQ, rfq_id)
    if rfq is None:
        raise ValueError("RFQ not found")

    items = db.scalars(select(RFQItem).where(RFQItem.rfq_id == rfq.id).order_by(RFQItem.created_at.asc())).all()
    extracted_parts = [
        ExtractedPart(
            part_no=item.part_no,
            material=item.material,
            qty=item.qty,
            tolerance_notes=item.tolerance_notes,
        )
        for item in items
    ]
    return RFQDetailResponse(
        id=rfq.id,
        tenant_id=rfq.tenant_id,
        customer_name=rfq.customer_name,
        status=rfq.status,
        source_filename=rfq.source_filename,
        source_email_id=rfq.source_email_id,
        created_at=rfq.created_at,
        extracted_parts=extracted_parts,
    )


def _rfq_item_counts(db: Session, rfq_ids: List[str]) -> Dict[str, int]:
    if not rfq_ids:
        return {}
    rows = db.execute(
        select(RFQItem.rfq_id, func.count(RFQItem.id))
        .where(RFQItem.rfq_id.in_(rfq_ids))
        .group_by(RFQItem.rfq_id)
    ).all()
    return {rfq_id: int(item_count) for rfq_id, item_count in rows}
