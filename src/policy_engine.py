
import json
from pathlib import Path
from decimal import Decimal

from src.models import RiskLevel, TriageCase, WorkflowStatus


POLICY_PATH = (
    Path(__file__).resolve().parents[1]
    / "config"
    / "policies.json"
)


def load_policies() -> dict:
    return json.loads(
        POLICY_PATH.read_text(encoding="utf-8")
    )


def evaluate_case(case: TriageCase) -> TriageCase:

    if case.workflow_status != WorkflowStatus.EXTRACTED:
        raise ValueError("Only extracted cases can be evaluated.")

    try:
        policies = load_policies()
        invoice = case.invoice

        high_risk_flags = []
        review_flags = []

        case.policy_version = policies["policy_version"]

        # Rule 1: Mandatory field validation
        missing_fields = [
            field
            for field in policies["required_fields"]
            if not getattr(invoice, field, None)
        ]

        if missing_fields:
            review_flags.append(
                f"Missing mandatory fields: {', '.join(missing_fields)}"
            )

        # Rule 2: Spend threshold
        max_amount = Decimal(
            str(policies["max_auto_approval_amount"])
        )

        if invoice.amount is not None:
            if invoice.amount > max_amount:
                high_risk_flags.append(
                    f"Invoice amount exceeds approval limit of {max_amount}"
                )

        # Rule 3: Currency validation
        if invoice.currency is not None:
            if invoice.currency not in policies["allowed_currencies"]:
                high_risk_flags.append(
                    f"Unsupported currency: {invoice.currency}"
                )

        # Rule 4: Confidence threshold
        threshold = policies["confidence_threshold"]

        if case.confidence_score < threshold:
            review_flags.append(
                f"Confidence below threshold of {threshold}%"
            )

        case.risk_flags = high_risk_flags + review_flags

        # Decision routing
        if high_risk_flags:
            case.risk_level = RiskLevel.HIGH
            case.workflow_status = WorkflowStatus.ESCALATED
            case.decision_rationale.append(
                "High-risk policy violation requires escalation."
            )

        elif review_flags:
            case.risk_level = RiskLevel.MEDIUM
            case.workflow_status = WorkflowStatus.PENDING_REVIEW
            case.decision_rationale.append(
                "Human review required before approval."
            )

        else:
            case.risk_level = RiskLevel.LOW

            if case.risk_level.value in policies["auto_approval_risk_levels"]:
                case.workflow_status = WorkflowStatus.AUTO_APPROVED
                case.decision_rationale.append(
                    "All configured approval conditions satisfied."
                )
            else:
                case.workflow_status = WorkflowStatus.PENDING_REVIEW
                case.decision_rationale.append(
                    "Risk level not eligible for automatic approval."
                )

    except Exception as error:
        # Fail closed: never approve when evaluation fails
        case.risk_level = RiskLevel.HIGH
        case.workflow_status = WorkflowStatus.FAILED
        case.risk_flags.append("Policy evaluation failure")
        case.decision_rationale.append(
            f"Automatic approval blocked: {type(error).__name__}"
        )

    return case
