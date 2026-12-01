from datetime import date
from decimal import Decimal
from enum import Enum
from uuid import uuid4

from pydantic import BaseModel, Field


class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class WorkflowStatus(str, Enum):
    RECEIVED = "RECEIVED"
    EXTRACTED = "EXTRACTED"
    AUTO_APPROVED = "AUTO_APPROVED"
    PENDING_REVIEW = "PENDING_REVIEW"
    ESCALATED = "ESCALATED"
    HUMAN_APPROVED = "HUMAN_APPROVED"
    REJECTED = "REJECTED"
    OVERRIDDEN = "OVERRIDDEN"
    FAILED = "FAILED"


class InvoiceData(BaseModel):
    vendor_name: str | None = None
    invoice_number: str | None = None
    invoice_date: date | None = None
    amount: Decimal | None = Field(default=None, gt=0)
    currency: str | None = None
    purchase_order: str | None = None
    payment_terms: str | None = None
    service_description: str | None = None


class TriageCase(BaseModel):
    case_id: str = Field(
        default_factory=lambda: str(uuid4())
    )
    invoice: InvoiceData
    confidence_score: float = Field(ge=0, le=100)
    risk_level: RiskLevel | None = None
    risk_flags: list[str] = Field(default_factory=list)
    decision_rationale: list[str] = Field(default_factory=list)
    workflow_status: WorkflowStatus = WorkflowStatus.RECEIVED
    policy_version: str | None = None
    processing_latency_ms: float = Field(default=0, ge=0)
    reviewer_id: str | None = None
    reviewer_justification: str | None = None
    audit_log: list[dict] = Field(default_factory=list)
    extraction_method: str = "RULE_BASED"
    model_name: str | None = None
    input_tokens: int = Field(default=0, ge=0)
    output_tokens: int = Field(default=0, ge=0)
    total_tokens: int = Field(default=0, ge=0)
    extraction_evidence: dict[str, str] = Field(default_factory=dict)
