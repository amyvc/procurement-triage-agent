
import json
from pathlib import Path

import pytest

from src.extraction import extract_invoice
from src.pipeline import process_document
from src.models import RiskLevel, WorkflowStatus


DATA_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "test_invoices.json"
)

TEST_CASES = json.loads(
    DATA_PATH.read_text(encoding="utf-8")
)


def mock_llm_extraction(document):
    case = extract_invoice(document)

    case.extraction_method = "LLM"
    case.model_name = "mock-gemini"
    case.input_tokens = 200
    case.output_tokens = 300
    case.total_tokens = 500

    return case


@pytest.mark.parametrize("test_case", TEST_CASES)
def test_llm_policy_integration(monkeypatch, test_case):

    monkeypatch.setattr(
        "src.llm_extraction.extract_invoice_llm",
        mock_llm_extraction,
    )

    case = process_document(
        test_case["document"],
        extraction_mode="LLM",
    )

    assert case.extraction_method == "LLM"
    assert case.workflow_status.value == test_case["expected_status"]
    assert case.risk_level.value == test_case["expected_risk"]
    assert case.total_tokens == 500
    assert len(case.audit_log) == 2


@pytest.mark.parametrize(
    "error_message",
    [
        "503 Service unavailable",
        "429 Rate limit exceeded",
        "Malformed JSON response",
        "API configuration missing",
    ],
)
def test_llm_failure_blocks_approval(monkeypatch, error_message):

    def failing_extraction(document):
        raise RuntimeError(error_message)

    monkeypatch.setattr(
        "src.llm_extraction.extract_invoice_llm",
        failing_extraction,
    )

    case = process_document(
        TEST_CASES[0]["document"],
        extraction_mode="LLM",
    )

    assert case.workflow_status == WorkflowStatus.FAILED
    assert case.risk_level == RiskLevel.HIGH
    assert case.confidence_score == 0
    assert case.extraction_method == "LLM"

    assert case.audit_log[0]["event_type"] == "EXTRACTION_FAILED"

    assert (
        case.audit_log[0]["details"]["automatic_approval_blocked"]
        is True
    )


def test_llm_missing_verified_evidence(monkeypatch):

    def incomplete_extraction(document):
        case = mock_llm_extraction(document)
        case.invoice.purchase_order = None
        case.confidence_score = 70
        return case

    monkeypatch.setattr(
        "src.llm_extraction.extract_invoice_llm",
        incomplete_extraction,
    )

    case = process_document(
        TEST_CASES[0]["document"],
        extraction_mode="LLM",
    )

    assert case.workflow_status == WorkflowStatus.PENDING_REVIEW


def test_invalid_extraction_mode():

    with pytest.raises(ValueError):
        process_document(
            TEST_CASES[0]["document"],
            extraction_mode="UNSUPPORTED",
        )
