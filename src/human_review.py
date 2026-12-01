
from src.models import TriageCase, WorkflowStatus, RiskLevel
from src.audit import log_event
from src.policy_engine import load_policies


def review_case(
    case: TriageCase,
    action: str,
    reviewer_id: str,
    justification: str,
) -> TriageCase:

    allowed_states = {
        WorkflowStatus.PENDING_REVIEW,
        WorkflowStatus.ESCALATED,
    }

    if case.workflow_status not in allowed_states:
        raise ValueError("This case is not eligible for review.")

    policies = load_policies()
    review_policy = policies["human_review"]

    if not review_policy["enabled"]:
        raise ValueError("Human review is disabled.")

    if case.policy_version != policies["policy_version"]:
        raise ValueError("Policy changed. Re-evaluation required.")

    reviewer_id = reviewer_id.strip()
    justification = justification.strip()
    action = action.strip().upper()

    if not reviewer_id:
        raise ValueError("Reviewer identity is required.")

    if not justification:
        raise ValueError("Decision justification is required.")

    previous_status = case.workflow_status

    if action == "APPROVE":

        if case.risk_level != RiskLevel.MEDIUM:
            raise ValueError(
                "Standard approval is only permitted for medium-risk cases."
            )

        case.workflow_status = WorkflowStatus.HUMAN_APPROVED

    elif action == "REJECT":

        case.workflow_status = WorkflowStatus.REJECTED

    elif action == "OVERRIDE":

        if not review_policy["allow_override"]:
            raise ValueError("Policy overrides are disabled.")

        case.workflow_status = WorkflowStatus.OVERRIDDEN

    else:
        raise ValueError("Unsupported review action.")

    case.reviewer_id = reviewer_id
    case.reviewer_justification = justification

    case.decision_rationale.append(
        f"Human decision: {action}. Justification: {justification}"
    )

    log_event(
        case,
        event_type="HUMAN_REVIEW_COMPLETED",
        actor=reviewer_id,
        details={
            "action": action,
            "previous_status": previous_status.value,
            "new_status": case.workflow_status.value,
            "justification": justification,
            "original_risk_level": case.risk_level.value,
        },
    )

    return case
