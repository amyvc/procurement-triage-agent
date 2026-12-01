
import json
from pathlib import Path

from src.pipeline import process_document
from src.audit import calculate_metrics


DATA_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "test_invoices.json"
)

TEST_CASES = json.loads(
    DATA_PATH.read_text(encoding="utf-8")
)


def test_audit_events():
    case = process_document(TEST_CASES[0]["document"])

    assert len(case.audit_log) == 2

    assert (
        case.audit_log[0]["event_type"]
        == "EXTRACTION_COMPLETED"
    )

    assert (
        case.audit_log[1]["event_type"]
        == "POLICY_EVALUATED"
    )


def test_audit_case_traceability():
    case = process_document(TEST_CASES[0]["document"])

    for event in case.audit_log:
        assert event["case_id"] == case.case_id
        assert event["timestamp"]
        assert event["event_id"]


def test_policy_version_logged():
    case = process_document(TEST_CASES[0]["document"])

    assert case.audit_log[1]["policy_version"] == "1.0"


def test_operational_metrics():
    cases = [
        process_document(item["document"])
        for item in TEST_CASES
    ]

    metrics = calculate_metrics(cases)

    assert metrics["total_cases"] == 3
    assert metrics["auto_approved"] == 1
    assert metrics["pending_review"] == 1
    assert metrics["escalated"] == 1
    assert metrics["audit_event_count"] == 6
    assert metrics["straight_through_processing_rate"] == 33.33
    assert metrics["human_review_rate"] == 66.67


def test_empty_metrics():
    metrics = calculate_metrics([])

    assert metrics["total_cases"] == 0
    assert metrics["straight_through_processing_rate"] == 0


def test_llm_telemetry():
    case = process_document(TEST_CASES[0]["document"])

    # Simulated LLM metadata for offline testing
    case.extraction_method = "LLM"
    case.model_name = "test-model"
    case.input_tokens = 230
    case.output_tokens = 312
    case.total_tokens = 542

    metrics = calculate_metrics([case])

    assert metrics["llm_tokens_used"] == 542
    assert metrics["llm_input_tokens"] == 230
    assert metrics["llm_output_tokens"] == 312
    assert metrics["llm_cases"] == 1
    assert metrics["rule_based_cases"] == 0


def test_rule_based_token_usage():
    case = process_document(TEST_CASES[0]["document"])

    metrics = calculate_metrics([case])

    assert metrics["llm_tokens_used"] == 0
    assert metrics["rule_based_cases"] == 1


def test_llm_audit_metadata():
    from src.audit import log_extraction

    case = process_document(TEST_CASES[0]["document"])

    case.extraction_method = "LLM"
    case.model_name = "test-model"
    case.total_tokens = 542

    log_extraction(case)

    event = case.audit_log[-1]

    assert event["details"]["extraction_method"] == "LLM"
    assert event["details"]["total_tokens"] == 542
    assert event["details"]["model_name"] == "test-model"
