import re
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.rfq import QuoteDraft, QuoteLine, RFQ, RFQItem
from app.schemas.quotes import QuoteDraftCreate, QuoteDraftOut, QuoteLineOut, QuoteSummaryResponse


MATERIAL_UNIT_COST = {
    "aluminum": 8.0,
    "aluminium": 8.0,
    "steel": 11.5,
    "stainless": 13.5,
    "titanium": 24.0,
    "brass": 15.0,
    "copper": 14.0,
    "inconel": 28.0,
}


def generate_quote_draft(db: Session, payload: QuoteDraftCreate) -> QuoteDraftOut:
    rfq = db.get(RFQ, payload.rfq_id)
    if rfq is None:
        raise ValueError("RFQ not found")

    if payload.items:
        lines = [
            QuoteLineOut(
                part_no=item.part_no,
                est_hours=item.est_hours,
                machine_type=item.machine_type,
                material_cost=item.material_cost,
                labor_cost=item.labor_cost,
                risk_factor=1.0 if item.est_hours < 3 else 1.15,
            )
            for item in payload.items
        ]
    else:
        rfq_items = db.scalars(select(RFQItem).where(RFQItem.rfq_id == payload.rfq_id)).all()
        if not rfq_items:
            raise ValueError("RFQ has no analyzed items")
        lines = [_cost_from_rfq_item(item, rfq.source_text or "") for item in rfq_items]

    assumptions = [
        "Human approval required before customer send.",
        "Pricing includes setup and process complexity heuristics from RFQ text.",
    ]

    subtotal = sum(line.material_cost + line.labor_cost for line in lines)
    quote_draft = QuoteDraft(
        rfq_id=payload.rfq_id,
        subtotal=round(subtotal, 2),
        margin_pct=payload.margin_pct,
        lead_time_days=payload.lead_time_days,
        assumptions={"items": assumptions},
        status="PENDING_APPROVAL",
    )
    db.add(quote_draft)
    db.flush()

    persisted_lines = [
        QuoteLine(
            quote_draft_id=quote_draft.id,
            part_no=line.part_no,
            est_hours=line.est_hours,
            machine_type=line.machine_type,
            material_cost=line.material_cost,
            labor_cost=line.labor_cost,
            risk_factor=line.risk_factor,
        )
        for line in lines
    ]
    db.add_all(persisted_lines)
    db.commit()
    db.refresh(quote_draft)

    return _to_schema(quote_draft, persisted_lines)


def get_quote_draft(db: Session, quote_id: str) -> QuoteDraftOut:
    quote_draft = db.get(QuoteDraft, quote_id)
    if quote_draft is None:
        raise ValueError("Quote draft not found")
    quote_lines = db.scalars(
        select(QuoteLine).where(QuoteLine.quote_draft_id == quote_id).order_by(QuoteLine.created_at.asc())
    ).all()
    return _to_schema(quote_draft, quote_lines)


def list_quote_drafts(db: Session, tenant_id: str, limit: int) -> List[QuoteSummaryResponse]:
    rfqs = db.scalars(select(RFQ).where(RFQ.tenant_id == tenant_id)).all()
    rfq_by_id = {rfq.id: rfq for rfq in rfqs}
    if not rfq_by_id:
        return []

    rfq_ids = list(rfq_by_id.keys())
    quote_rows = db.scalars(
        select(QuoteDraft).where(QuoteDraft.rfq_id.in_(rfq_ids)).order_by(QuoteDraft.created_at.desc()).limit(limit)
    ).all()
    summaries: List[QuoteSummaryResponse] = []
    for quote in quote_rows:
        rfq = rfq_by_id.get(quote.rfq_id)
        summaries.append(
            QuoteSummaryResponse(
                id=quote.id,
                rfq_id=quote.rfq_id,
                tenant_id=rfq.tenant_id if rfq else tenant_id,
                customer_name=rfq.customer_name if rfq else "Unknown",
                subtotal=round(quote.subtotal, 2),
                margin_pct=quote.margin_pct,
                status=quote.status,
                created_at=quote.created_at,
            )
        )
    return summaries


def _to_schema(quote_draft: QuoteDraft, quote_lines: List[QuoteLine]) -> QuoteDraftOut:
    return QuoteDraftOut(
        id=quote_draft.id,
        rfq_id=quote_draft.rfq_id,
        subtotal=round(quote_draft.subtotal, 2),
        margin_pct=quote_draft.margin_pct,
        lead_time_days=quote_draft.lead_time_days,
        assumptions=list(quote_draft.assumptions.get("items", [])),
        status=quote_draft.status,
        lines=[
            QuoteLineOut(
                part_no=line.part_no,
                est_hours=line.est_hours,
                machine_type=line.machine_type,
                material_cost=line.material_cost,
                labor_cost=line.labor_cost,
                risk_factor=line.risk_factor,
            )
            for line in quote_lines
        ],
    )


def _cost_from_rfq_item(rfq_item: RFQItem, rfq_text: str) -> QuoteLineOut:
    material_cost_factor = _material_cost_factor(rfq_item.material)
    tolerance_factor = _tolerance_factor(rfq_item.tolerance_notes)
    complexity_factor = _complexity_factor(rfq_text)
    machine_type = _machine_type(rfq_item.material, rfq_text, rfq_item.tolerance_notes)

    material_cost = round(material_cost_factor * rfq_item.qty * (1.0 + 0.02 * complexity_factor), 2)
    setup_hours = 0.4 if rfq_item.qty <= 20 else 0.75
    cycle_hours = rfq_item.qty * 0.11 * tolerance_factor * complexity_factor
    est_hours = round(setup_hours + cycle_hours, 2)

    labor_rate = 95.0 if "5-axis" in machine_type.lower() else 88.0
    labor_cost = round(est_hours * labor_rate, 2)
    risk_factor = round(min(1.6, 1.0 + ((tolerance_factor - 1.0) * 0.8) + ((complexity_factor - 1.0) * 0.4)), 2)

    return QuoteLineOut(
        part_no=rfq_item.part_no,
        est_hours=est_hours,
        machine_type=machine_type,
        material_cost=material_cost,
        labor_cost=labor_cost,
        risk_factor=risk_factor,
    )


def _material_cost_factor(material: str) -> float:
    lowered = material.lower()
    for name, value in MATERIAL_UNIT_COST.items():
        if name in lowered:
            return value
    return 11.5


def _tolerance_factor(tolerance_notes: Optional[str]) -> float:
    if not tolerance_notes:
        return 1.0
    lowered = tolerance_notes.lower()
    match = re.search(r"([0-9]*\.?[0-9]+)", lowered)
    if not match:
        return 1.0
    value = float(match.group(1))
    if "mm" in lowered:
        tol_mm = value
    elif "in" in lowered or '"' in lowered:
        tol_mm = value * 25.4
    else:
        tol_mm = value

    if tol_mm <= 0.05:
        return 1.45
    if tol_mm <= 0.1:
        return 1.25
    if tol_mm <= 0.2:
        return 1.12
    return 1.0


def _complexity_factor(rfq_text: str) -> float:
    lowered = rfq_text.lower()
    keywords = ["thread", "anodize", "heat treat", "weld", "tight tolerance", "surface finish", "grind"]
    matches = sum(1 for keyword in keywords if keyword in lowered)
    return min(1.4, 1.0 + (0.05 * matches))


def _machine_type(material: str, rfq_text: str, tolerance_notes: Optional[str]) -> str:
    lowered_text = rfq_text.lower()
    lowered_material = material.lower()
    if "lathe" in lowered_text or "turning" in lowered_text:
        return "CNC-Lathe"
    if "laser" in lowered_text or "sheet" in lowered_text:
        return "Laser-Cut"
    if "5-axis" in lowered_text or "5 axis" in lowered_text:
        return "CNC-5-Axis"
    if "titanium" in lowered_material:
        return "CNC-5-Axis"
    if tolerance_notes and _tolerance_factor(tolerance_notes) >= 1.3:
        return "CNC-Precision-Mill"
    return "CNC-Mill"
