
import json
from pathlib import Path
from decimal import Decimal

from src.extraction import extract_invoice
from src.models import WorkflowStatus


DATA_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "test_invoices.json"
)

TEST_CASES = json.loads(
    DATA_PATH.read_text(encoding="utf-8")
)


def test_clean_invoice():
    case = extract_invoice(TEST_CASES[0]["document"])

    assert case.invoice.vendor_name == "Atlas Office GmbH"
    assert case.invoice.amount == Decimal("2400.00")
    assert case.invoice.currency == "EUR"
    assert case.confidence_score == 100
    assert case.workflow_status == WorkflowStatus.EXTRACTED


def test_incomplete_invoice():
    case = extract_invoice(TEST_CASES[1]["document"])

    assert case.invoice.purchase_order is None
    assert case.confidence_score == 70


def test_high_value_invoice():
    case = extract_invoice(TEST_CASES[2]["document"])

    assert case.invoice.amount == Decimal("18000.00")
    assert case.confidence_score == 100


def test_empty_document():
    case = extract_invoice("")

    assert case.confidence_score == 0
    assert case.invoice.vendor_name is None


def test_invalid_amount():
    case = extract_invoice("Amount: EUR invalid")

    assert case.invoice.amount is None


def test_invalid_date():
    case = extract_invoice("Date: invalid")

    assert case.invoice.invoice_date is None
