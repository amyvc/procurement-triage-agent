
from datetime import datetime, timezone
from uuid import uuid4

from src.models import TriageCase, WorkflowStatus


def log_event(
    case: TriageCase,
    event_type: str,
    actor: str = "SYSTEM",
    details: dict | None = None,
) -> TriageCase:

    event = {
        "event_id": str(uuid4()),
        "case_id": case.case_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event_type": event_type,
        "actor": actor,
        "workflow_status": case.workflow_status.value,
        "policy_version": case.policy_version,
        "details": details or {},
    }

    case.audit_log.append(event)

    return case

# This ensures that each extraction event identifies
# which engine and model were used.

def log_extraction(case: TriageCase) -> TriageCase:
    return log_event(
        case,
        event_type="EXTRACTION_COMPLETED",
        actor="EXTRACTION_ENGINE",
        details={
            "extraction_method": case.extraction_method,
            "model_name": case.model_name,
            "confidence_score": case.confidence_score,
            "processing_latency_ms": case.processing_latency_ms,
            "input_tokens": case.input_tokens,
            "output_tokens": case.output_tokens,
            "total_tokens": case.total_tokens,
            "extraction_evidence": dict(case.extraction_evidence),
        },
    )



def log_policy_decision(case: TriageCase) -> TriageCase:
    return log_event(
        case,
        event_type="POLICY_EVALUATED",
        actor="POLICY_ENGINE",
        details={
            "risk_level": (
                case.risk_level.value
                if case.risk_level else None
            ),
            "risk_flags": list(case.risk_flags),
            "decision_rationale": list(case.decision_rationale),
        },
    )


def calculate_metrics(cases: list[TriageCase]) -> dict:

    total = len(cases)

    auto_approved = sum(
        case.workflow_status == WorkflowStatus.AUTO_APPROVED
        for case in cases
    )

    pending_review = sum(
        case.workflow_status == WorkflowStatus.PENDING_REVIEW
        for case in cases
    )

    escalated = sum(
        case.workflow_status == WorkflowStatus.ESCALATED
        for case in cases
    )

    failed = sum(
        case.workflow_status == WorkflowStatus.FAILED
        for case in cases
    )

    review_required = sum(
        case.workflow_status in {
            WorkflowStatus.PENDING_REVIEW,
            WorkflowStatus.ESCALATED,
            WorkflowStatus.HUMAN_APPROVED,
            WorkflowStatus.REJECTED,
            WorkflowStatus.OVERRIDDEN,
        }
        for case in cases
    )

    return {
        "total_cases": total,
        "auto_approved": auto_approved,
        "pending_review": pending_review,
        "escalated": escalated,
        "failed": failed,
        "straight_through_processing_rate": round(
            auto_approved / total * 100, 2
        ) if total else 0,
        "human_review_rate": round(
            review_required / total * 100, 2
        ) if total else 0,
        "average_confidence_score": round(
            sum(c.confidence_score for c in cases) / total, 2
        ) if total else 0,
        "average_extraction_latency_ms": round(
            sum(c.processing_latency_ms for c in cases) / total, 3
        ) if total else 0,
        "audit_event_count": sum(
            len(c.audit_log) for c in cases
        ),
        
        "llm_tokens_used": sum(
            c.total_tokens for c in cases
        ),
        "llm_input_tokens": sum(
            c.input_tokens for c in cases
        ),
        "llm_output_tokens": sum(
            c.output_tokens for c in cases
        ),
        "llm_cases": sum(
            c.extraction_method == "LLM"
            for c in cases
        ),
        "rule_based_cases": sum(
            c.extraction_method == "RULE_BASED"
            for c in cases
        ),
        "estimated_llm_cost_eur": None,

    }
