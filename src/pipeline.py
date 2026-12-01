
from src.extraction import extract_invoice
from src.policy_engine import evaluate_case
from src.audit import log_extraction, log_policy_decision, log_event

from src.models import (
    TriageCase,
    InvoiceData,
    RiskLevel,
    WorkflowStatus,
)


def process_document(
    document: str,
    extraction_mode: str = "RULE_BASED",
) -> TriageCase:

    extraction_mode = extraction_mode.strip().upper()

    if extraction_mode not in {"RULE_BASED", "LLM"}:
        raise ValueError("Unsupported extraction mode.")

    try:
        # Step 1: Select extraction engine
        if extraction_mode == "LLM":
            from src.llm_extraction import extract_invoice_llm

            case = extract_invoice_llm(document)

        else:
            case = extract_invoice(document)

        # Step 2: Record extraction telemetry
        log_extraction(case)

    except Exception as error:

        # Fail closed: never approve when extraction fails
        case = TriageCase(
            invoice=InvoiceData(),
            confidence_score=0,
            extraction_method=extraction_mode,
            risk_level=RiskLevel.HIGH,
            workflow_status=WorkflowStatus.FAILED,
            risk_flags=["Extraction failure"],
            decision_rationale=[
                "Automatic approval blocked.",
                f"Extraction failed: {type(error).__name__}",
            ],
        )

        log_event(
            case,
            event_type="EXTRACTION_FAILED",
            actor="EXTRACTION_ENGINE",
            details={
                "extraction_method": extraction_mode,
                "error_type": type(error).__name__,
                "automatic_approval_blocked": True,
            },
        )

        return case

    # Step 3: Apply deterministic business policies
    case = evaluate_case(case)

    # Step 4: Record policy decision
    log_policy_decision(case)

    return case
