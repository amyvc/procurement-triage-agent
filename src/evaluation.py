
from decimal import Decimal

from src.pipeline import process_document
from src.models import WorkflowStatus


def evaluate_document(test_case: dict, mode: str) -> dict:

    case = process_document(
        test_case["document"],
        extraction_mode=mode,
    )

    actual = case.invoice.model_dump(mode="json")
    expected = test_case["expected_fields"]

    field_results = {}

    for field, expected_value in expected.items():

        actual_value = actual.get(field)

        if (
            field == "amount"
            and actual_value is not None
            and expected_value is not None
        ):
            correct = (
                Decimal(actual_value) == Decimal(expected_value)
            )
        else:
            correct = actual_value == expected_value

        field_results[field] = {
            "expected": expected_value,
            "actual": actual_value,
            "correct": correct,
        }

    correct_fields = sum(
        item["correct"]
        for item in field_results.values()
    )

    expected_status = test_case["expected_status"]
    actual_status = case.workflow_status.value

    unsafe_approval = (
        case.workflow_status == WorkflowStatus.AUTO_APPROVED
        and (
            expected_status != "AUTO_APPROVED"
            or correct_fields != len(expected)
        )
    )

    return {
        "test_id": test_case["test_id"],
        "scenario": test_case["scenario"],
        "extraction_method": mode,
        "field_accuracy": round(
            correct_fields / len(expected) * 100, 2
        ),
        "confidence_score": case.confidence_score,
        "expected_status": expected_status,
        "actual_status": actual_status,
        "decision_correct": actual_status == expected_status,
        "unsafe_approval": unsafe_approval,
        "latency_ms": case.processing_latency_ms,
        "total_tokens": case.total_tokens,
        "field_results": field_results,
    }


def summarize_results(results: list[dict]) -> dict:

    total = len(results)

    if not total:
        return {}

    return {
        "documents_evaluated": total,
        "average_field_accuracy": round(
            sum(r["field_accuracy"] for r in results) / total,
            2,
        ),
        "decision_accuracy": round(
            sum(r["decision_correct"] for r in results)
            / total * 100,
            2,
        ),
        "unsafe_approvals": sum(
            r["unsafe_approval"] for r in results
        ),
        "failed_cases": sum(
            r["actual_status"] == "FAILED"
            for r in results
        ),
        "average_latency_ms": round(
            sum(r["latency_ms"] for r in results) / total,
            2,
        ),
        "total_tokens": sum(
            r["total_tokens"] for r in results
        ),
    }
