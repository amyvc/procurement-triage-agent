
from src.extraction import extract_invoice
from src.policy_engine import evaluate_case
from src.audit import log_extraction, log_policy_decision
from src.models import TriageCase


def process_document(document: str) -> TriageCase:

    # Step 1: Extract invoice information
    case = extract_invoice(document)

    # Step 2: Record extraction telemetry
    log_extraction(case)

    # Step 3: Evaluate business policies
    case = evaluate_case(case)

    # Step 4: Record policy decision
    log_policy_decision(case)

    return case
