
import json
from pathlib import Path

import pytest

from src.pipeline import process_document
from src.human_review import review_case
from src.models import WorkflowStatus, RiskLevel


DATA_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "test_invoices.json"
)

TEST_CASES = json.loads(
    DATA_PATH.read_text(encoding="utf-8")
)


def test_human_approval():
    case = process_document(TEST_CASES[1]["document"])

    review_case(
        case, "APPROVE",
        "reviewer-01", "Exception accepted for triage."
    )

    assert case.workflow_status == WorkflowStatus.HUMAN_APPROVED
    assert len(case.audit_log) == 3


def test_human_rejection():
    case = process_document(TEST_CASES[2]["document"])

    review_case(
        case, "REJECT",
        "reviewer-01", "Spend limit exceeded."
    )

    assert case.workflow_status == WorkflowStatus.REJECTED


def test_high_risk_approval_blocked():
    case = process_document(TEST_CASES[2]["document"])

    with pytest.raises(ValueError):
        review_case(
            case, "APPROVE",
            "reviewer-01", "Attempted approval."
        )

    assert case.workflow_status == WorkflowStatus.ESCALATED


def test_policy_override():
    case = process_document(TEST_CASES[2]["document"])

    review_case(
        case, "OVERRIDE",
        "reviewer-01", "Simulated policy exception."
    )

    assert case.workflow_status == WorkflowStatus.OVERRIDDEN
    assert case.risk_level == RiskLevel.HIGH
    assert case.risk_flags
    assert len(case.audit_log) == 3


def test_missing_justification():
    case = process_document(TEST_CASES[1]["document"])

    with pytest.raises(ValueError):
        review_case(
            case, "APPROVE", "reviewer-01", ""
        )


def test_review_completed_case_blocked():
    case = process_document(TEST_CASES[0]["document"])

    with pytest.raises(ValueError):
        review_case(
            case, "REJECT",
            "reviewer-01", "Attempted status change."
        )
