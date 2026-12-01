
import json
from pathlib import Path
from decimal import Decimal

import pytest

from src.extraction import extract_invoice
from src.policy_engine import evaluate_case
from src.models import RiskLevel, WorkflowStatus


DATA_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "test_invoices.json"
)

TEST_CASES = json.loads(
    DATA_PATH.read_text(encoding="utf-8")
)


@pytest.mark.parametrize("test_case", TEST_CASES)
def test_expected_policy_outcome(test_case):
    case = extract_invoice(test_case["document"])
    result = evaluate_case(case)

    assert result.risk_level.value == test_case["expected_risk"]
    assert result.workflow_status.value == test_case["expected_status"]


def test_confidence_at_threshold():
    case = extract_invoice(TEST_CASES[0]["document"])
    case.confidence_score = 85

    result = evaluate_case(case)

    assert result.workflow_status == WorkflowStatus.AUTO_APPROVED


def test_confidence_below_threshold():
    case = extract_invoice(TEST_CASES[0]["document"])
    case.confidence_score = 84

    result = evaluate_case(case)

    assert result.workflow_status == WorkflowStatus.PENDING_REVIEW


def test_spend_at_limit():
    case = extract_invoice(TEST_CASES[0]["document"])
    case.invoice.amount = Decimal("10000.00")

    result = evaluate_case(case)

    assert result.workflow_status == WorkflowStatus.AUTO_APPROVED


def test_spend_above_limit():
    case = extract_invoice(TEST_CASES[0]["document"])
    case.invoice.amount = Decimal("10000.01")

    result = evaluate_case(case)

    assert result.workflow_status == WorkflowStatus.ESCALATED
    assert result.risk_level == RiskLevel.HIGH


def test_unsupported_currency():
    case = extract_invoice(TEST_CASES[0]["document"])
    case.invoice.currency = "USD"

    result = evaluate_case(case)

    assert result.workflow_status == WorkflowStatus.ESCALATED


def test_high_confidence_missing_field():
    case = extract_invoice(TEST_CASES[0]["document"])
    case.invoice.purchase_order = None
    case.confidence_score = 100

    result = evaluate_case(case)

    assert result.workflow_status == WorkflowStatus.PENDING_REVIEW


def test_fail_closed(monkeypatch):
    def broken_policy():
        raise RuntimeError("Configuration unavailable")

    monkeypatch.setattr(
        "src.policy_engine.load_policies",
        broken_policy
    )

    case = extract_invoice(TEST_CASES[0]["document"])
    result = evaluate_case(case)

    assert result.workflow_status == WorkflowStatus.FAILED
