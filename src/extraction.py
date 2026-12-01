
import re
import time
from datetime import date
from decimal import Decimal

from src.models import (
    InvoiceData,
    TriageCase,
    WorkflowStatus,
)


def extract_field(text: str, label: str) -> str | None:
    pattern = rf"^{re.escape(label)}:[ \t]*(.+)$"
    match = re.search(pattern, text, re.MULTILINE | re.IGNORECASE)

    if not match:
        return None

    value = match.group(1).strip()

    if value.lower() in {"not provided", "unknown", "n/a", ""}:
        return None

    return value


def extract_invoice(document: str) -> TriageCase:
    start_time = time.perf_counter()

    amount = None
    currency = None
    invoice_date = None

    amount_text = extract_field(document, "Amount")

    if amount_text:
        match = re.fullmatch(
            r"([A-Z]{3})\s+(\d+(?:\.\d{1,2})?)",
            amount_text
        )

        if match:
            currency = match.group(1)
            parsed_amount = Decimal(match.group(2))

            if parsed_amount > 0:
                amount = parsed_amount

    date_text = extract_field(document, "Date")

    if date_text:
        try:
            invoice_date = date.fromisoformat(date_text)
        except ValueError:
            pass

    invoice = InvoiceData(
        vendor_name=extract_field(document, "Vendor"),
        invoice_number=extract_field(document, "Invoice"),
        invoice_date=invoice_date,
        amount=amount,
        currency=currency,
        purchase_order=extract_field(document, "PO"),
        payment_terms=extract_field(document, "Payment terms"),
        service_description=extract_field(document, "Description"),
    )

    field_weights = {
        "vendor_name": 15,
        "invoice_number": 15,
        "invoice_date": 10,
        "amount": 20,
        "currency": 10,
        "purchase_order": 30,
    }

    confidence = sum(
        weight
        for field, weight in field_weights.items()
        if getattr(invoice, field) is not None
    )

    missing_fields = [
        field
        for field in field_weights
        if getattr(invoice, field) is None
    ]

    rationale = [
        "Extraction performed using deterministic rules.",
        f"Weighted field completeness score: {confidence}%",
    ]

    if missing_fields:
        rationale.append(
            f"Missing or invalid fields: {', '.join(missing_fields)}"
        )

    latency = (time.perf_counter() - start_time) * 1000

    return TriageCase(
        invoice=invoice,
        confidence_score=confidence,
        workflow_status=WorkflowStatus.EXTRACTED,
        decision_rationale=rationale,
        processing_latency_ms=round(latency, 3),
    )
