import io
import re
from dataclasses import dataclass
from typing import List, Optional


MATERIAL_PATTERN = re.compile(
    r"\b(ALUMINUM|ALUMINIUM|STEEL|STAINLESS(?:\s+STEEL)?|TITANIUM|BRASS|COPPER|INCONEL)\b",
    re.IGNORECASE,
)
PART_PATTERN = re.compile(r"\b(?:PART|P/N|PN|ITEM)\s*[:#-]?\s*([A-Z0-9._-]{2,})", re.IGNORECASE)
BARE_PART_PATTERN = re.compile(r"\b([A-Z]{1,4}-\d{2,}[A-Z0-9-]*)\b", re.IGNORECASE)
QTY_PATTERN = re.compile(r"\b(?:QTY|QUANTITY)\s*[:=#-]?\s*(\d{1,6})\b", re.IGNORECASE)
TOL_PATTERN = re.compile(
    r"\b(?:TOL(?:ERANCE)?|TOL\.)\s*[:=#-]?\s*([+\-]?\s*\d*\.?\d+\s*(?:MM|IN|INCH|INCHES|\"))",
    re.IGNORECASE,
)


@dataclass
class ParsedRFQPart:
    part_no: str
    material: str
    qty: int
    tolerance_notes: Optional[str]


def extract_text_from_upload(file_bytes: bytes, filename: str, content_type: Optional[str]) -> str:
    normalized_name = filename.lower()
    is_pdf = (
        normalized_name.endswith(".pdf")
        or (content_type or "").lower() == "application/pdf"
        or file_bytes.startswith(b"%PDF")
    )
    if is_pdf:
        pdf_text = _extract_pdf_text(file_bytes)
        if pdf_text.strip():
            return pdf_text

    for encoding in ("utf-8", "latin-1"):
        try:
            decoded = file_bytes.decode(encoding)
            if decoded.strip():
                return decoded
        except UnicodeDecodeError:
            continue
    return ""


def parse_parts_from_text(source_text: str) -> List[ParsedRFQPart]:
    cleaned_text = _normalize_text(source_text)
    lines = [line.strip() for line in cleaned_text.splitlines() if line.strip()]

    default_material_match = MATERIAL_PATTERN.search(cleaned_text)
    default_material = default_material_match.group(1).title() if default_material_match else "Steel"
    tolerance_match = TOL_PATTERN.search(cleaned_text)
    global_tolerance = tolerance_match.group(1).strip() if tolerance_match else None

    parsed_parts: List[ParsedRFQPart] = []
    seen_part_numbers = set()

    for line in lines:
        part_match = PART_PATTERN.search(line)
        if not part_match:
            part_match = BARE_PART_PATTERN.search(line)
        if not part_match:
            continue

        part_no = part_match.group(1).upper()
        if part_no in seen_part_numbers:
            continue

        qty_match = QTY_PATTERN.search(line)
        qty = int(qty_match.group(1)) if qty_match else _extract_first_integer(line, fallback=1)

        material_match = MATERIAL_PATTERN.search(line)
        material = material_match.group(1).title() if material_match else default_material

        line_tolerance_match = TOL_PATTERN.search(line)
        tolerance_notes = line_tolerance_match.group(1).strip() if line_tolerance_match else global_tolerance

        parsed_parts.append(
            ParsedRFQPart(
                part_no=part_no,
                material=material,
                qty=max(1, qty),
                tolerance_notes=tolerance_notes,
            )
        )
        seen_part_numbers.add(part_no)

    if parsed_parts:
        return parsed_parts[:30]

    inferred_qty = _extract_first_integer(cleaned_text, fallback=1)
    fallback_part = ParsedRFQPart(
        part_no="PART-001",
        material=default_material,
        qty=max(1, inferred_qty),
        tolerance_notes=global_tolerance,
    )
    return [fallback_part]


def _extract_pdf_text(file_bytes: bytes) -> str:
    try:
        from pypdf import PdfReader
    except Exception:
        return ""

    try:
        reader = PdfReader(io.BytesIO(file_bytes))
    except Exception:
        return ""

    extracted_chunks = []
    for page in reader.pages:
        page_text = page.extract_text() or ""
        if page_text.strip():
            extracted_chunks.append(page_text)
    return "\n".join(extracted_chunks)


def _normalize_text(value: str) -> str:
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    value = re.sub(r"[ \t]+", " ", value)
    return value


def _extract_first_integer(value: str, fallback: int) -> int:
    match = re.search(r"\b(\d{1,6})\b", value)
    if not match:
        return fallback
    return int(match.group(1))
