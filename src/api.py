
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator

from src.pipeline import process_document
from src.policy_engine import load_policies
from src.models import TriageCase


app = FastAPI(
    title="Procurement Triage API",
    description=(
        "AI-powered invoice extraction, deterministic "
        "policy enforcement and human oversight."
    ),
    version="0.2.0",
)


class TriageRequest(BaseModel):
    document: str = Field(min_length=1, max_length=20000)
    extraction_mode: Literal["RULE_BASED", "LLM"] = "RULE_BASED"

    @field_validator("document")
    @classmethod
    def validate_document(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Document cannot be empty.")
        return value.strip()


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "procurement-triage-api",
        "version": "0.2.0",
    }


@app.get("/policies")
def get_policies():
    try:
        return load_policies()

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Policy configuration unavailable.",
        )


@app.post("/triage", response_model=TriageCase)
def triage_document(request: TriageRequest):

    return process_document(
        document=request.document,
        extraction_mode=request.extraction_mode,
    )
