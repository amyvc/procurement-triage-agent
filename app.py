
import json
from pathlib import Path

import streamlit as st

from src.pipeline import process_document
from src.audit import calculate_metrics
from src.human_review import review_case
from src.policy_engine import load_policies
from src.models import WorkflowStatus, RiskLevel


# --------------------------------------------------
# Page configuration
# --------------------------------------------------

st.set_page_config(
    page_title="Procurement Control Hub",
    page_icon="📄",
    layout="wide",
)

BASE_DIR = Path(__file__).resolve().parent

TEST_CASES = json.loads(
    (BASE_DIR / "data" / "test_invoices.json")
    .read_text(encoding="utf-8")
)

if "cases" not in st.session_state:
    st.session_state.cases = []

if "selected_case_id" not in st.session_state:
    st.session_state.selected_case_id = None


# --------------------------------------------------
# Sidebar
# --------------------------------------------------

st.sidebar.title("Control Hub")
st.sidebar.caption("Version 0.1")

st.sidebar.subheader("Active business policy")

try:
    policies = load_policies()
except Exception:
    st.error("Policy configuration unavailable. Processing blocked.")
    st.stop()

st.sidebar.write(
    f"Policy: {policies['policy_id']}"
)

st.sidebar.write(
    f"Version: {policies['policy_version']}"
)

st.sidebar.metric(
    "Confidence threshold",
    f"{policies['confidence_threshold']}%",
)

st.sidebar.metric(
    "Auto-approval limit",
    f"€{policies['max_auto_approval_amount']:,.0f}",
)

st.sidebar.subheader("Extraction configuration")

extraction_mode = st.sidebar.radio(
    "Extraction engine",
    options=["RULE_BASED", "LLM"],
    format_func=lambda mode: {
        "RULE_BASED": "Rule-based baseline",
        "LLM": "Gemini AI"
    }[mode],
)

if extraction_mode == "LLM":
    st.sidebar.info(
        "AI-powered extraction enabled. "
        "Use synthetic documents only."
    )
else:
    st.sidebar.caption(
        "Deterministic extraction baseline."
    )

st.sidebar.divider()

if st.sidebar.button("Reset session"):
    st.session_state.cases = []
    st.session_state.selected_case_id = None
    st.rerun()


# --------------------------------------------------
# Application header
# --------------------------------------------------

st.title("Enterprise Procurement & Compliance Triage Agent")

st.caption(
    "Invoice intelligence | Policy guardrails | "
    "Human oversight | Operational telemetry"
)

st.info(
    "Enterprise AI workflow prototype with rule-based "
    "and LLM-powered extraction, deterministic policy "
    "guardrails and human oversight. "
    "Synthetic data only. No real payment authorization."
)


# --------------------------------------------------
# Document input
# --------------------------------------------------

st.header("1. Document processing")

options = {
    f"{item['test_id']} — {item['scenario']}": item["document"]
    for item in TEST_CASES
}

options["Custom invoice"] = ""

scenario = st.selectbox(
    "Select invoice scenario",
    list(options.keys()),
)

document = st.text_area(
    "Invoice document",
    value=options[scenario],
    height=220,
    key=f"document_{scenario}",
)

if st.button(
    "Run triage agent",
    type="primary",
    disabled=not document.strip(),
):
    try:
        with st.spinner("Processing invoice..."):
            case = process_document(
            document,
            extraction_mode=extraction_mode,
)

        st.session_state.cases.append(case)
        st.session_state.selected_case_id = case.case_id

    except Exception as error:
        st.error(
            f"Processing failed: {type(error).__name__}. "
            "Automatic approval blocked."
        )


# --------------------------------------------------
# Operational telemetry
# --------------------------------------------------

st.divider()
st.header("2. Operational telemetry")

metrics = calculate_metrics(st.session_state.cases)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Processed invoices",
    metrics["total_cases"],
)

col2.metric(
    "Straight-through processing",
    f"{metrics['straight_through_processing_rate']}%",
)

col3.metric(
    "Human review required",
    f"{metrics['human_review_rate']}%",
)

col4.metric(
    "Audit events",
    metrics["audit_event_count"],
)

col5, col6, col7, col8 = st.columns(4)

col5.metric(
    "Average confidence",
    f"{metrics['average_confidence_score']}%",
)

col6.metric(
    "Average extraction latency",
    f"{metrics['average_extraction_latency_ms']} ms",
)

col7.metric(
    "Failed evaluations",
    metrics["failed"],
)

col8.metric(
    "LLM tokens used",
    metrics["llm_tokens_used"],
)

st.caption(
    "Metrics cover the current session only. "
    "Confidence is weighted field completeness, "
    "not calibrated extraction accuracy."
)


# --------------------------------------------------
# Case management
# --------------------------------------------------

st.divider()
st.header("3. Case management")

if not st.session_state.cases:
    st.info("Process an invoice to view its decision.")
    st.stop()

case_map = {
    case.case_id: case
    for case in st.session_state.cases
}

case_ids = list(case_map.keys())

selected_id = st.selectbox(
    "Select processed case",
    case_ids,
    index=case_ids.index(
        st.session_state.selected_case_id
    ),
    format_func=lambda cid: (
        f"{case_map[cid].invoice.vendor_name or 'Unknown vendor'}"
        f" | {case_map[cid].workflow_status.value}"
        f" | {cid[:8]}"
    ),
    key=f"case_selector_{len(case_ids)}",
)

case = case_map[selected_id]

st.session_state.selected_case_id = selected_id

left, middle, right = st.columns(3)

left.metric(
    "Extraction confidence",
    f"{case.confidence_score:.0f}%",
)

middle.metric(
    "Risk classification",
    case.risk_level.value if case.risk_level else "UNKNOWN",
)

right.metric(
    "Extraction latency",
    f"{case.processing_latency_ms} ms",
)

st.progress(case.confidence_score / 100)
st.subheader("Extraction telemetry")

t1, t2, t3, t4 = st.columns(4)

t1.metric("Extraction engine", case.extraction_method)
t2.metric("Input tokens", case.input_tokens)
t3.metric("Output tokens", case.output_tokens)
t4.metric("Total tokens", case.total_tokens)

if case.model_name:
    st.caption(f"AI model: {case.model_name}")

st.caption(
    "Confidence represents heuristic field completeness, "
    "not validated extraction accuracy."
)

if case.extraction_evidence:
    with st.expander("Supporting document evidence"):
        st.json(case.extraction_evidence)

status = case.workflow_status

if status == WorkflowStatus.AUTO_APPROVED:
    st.success(
        "AUTO_APPROVED — Eligible for straight-through processing."
    )

elif status == WorkflowStatus.PENDING_REVIEW:
    st.warning(
        "PENDING_REVIEW — Human intervention required."
    )

elif status == WorkflowStatus.ESCALATED:
    st.error(
        "ESCALATED — High-risk policy exception."
    )

elif status == WorkflowStatus.FAILED:
    st.error(
        "FAILED — Automatic approval blocked. "
        "Technical investigation required."
    )

else:
    st.info(f"Final human disposition: {status.value}")

if case.risk_flags:
    st.subheader("Risk flags")

    for flag in case.risk_flags:
        st.write(f"- {flag}")

st.subheader("Decision rationale")

for reason in case.decision_rationale:
    st.write(f"- {reason}")


# --------------------------------------------------
# Human-in-the-loop control interface
# --------------------------------------------------

if status in {
    WorkflowStatus.PENDING_REVIEW,
    WorkflowStatus.ESCALATED,
}:

    st.divider()
    st.header("4. Business-in-the-Loop review")

    st.warning(
        "Automated processing paused. "
        "A human decision is required."
    )

    if policies["human_review"]["enabled"]:

        with st.form(key=f"review_{case.case_id}"):

            reviewer = st.text_input(
                "Reviewer identity",
                placeholder="e.g. procurement-reviewer-01",
            )

            justification = st.text_area(
                "Decision justification",
                placeholder="Explain why this decision is appropriate.",
            )

            approve_col, reject_col, override_col = st.columns(3)

            with approve_col:
                approve = st.form_submit_button(
                    "Approve",
                    disabled=case.risk_level != RiskLevel.MEDIUM,
                )

            with reject_col:
                reject = st.form_submit_button("Reject")

            with override_col:
                override = st.form_submit_button(
                    "Override",
                    disabled=not policies["human_review"]["allow_override"],
                )

            action = None

            if approve:
                action = "APPROVE"
            elif reject:
                action = "REJECT"
            elif override:
                action = "OVERRIDE"

            if action:
                try:
                    review_case(
                        case,
                        action,
                        reviewer,
                        justification,
                    )

                    st.rerun()

                except Exception as error:
                    st.error(str(error))

    else:
        st.error("Human review is disabled by configuration.")

elif case.reviewer_id:

    st.subheader("Recorded human decision")

    st.write(f"Reviewer: {case.reviewer_id}")
    st.write(f"Justification: {case.reviewer_justification}")


# --------------------------------------------------
# Structured outputs and audit history
# --------------------------------------------------

st.divider()
st.header("5. Observability and audit trail")

data_tab, json_tab, audit_tab, history_tab = st.tabs(
    [
        "Extracted data",
        "JSON state",
        "Audit trail",
        "Case history",
    ]
)

with data_tab:

    invoice_data = case.invoice.model_dump(mode="json")

    st.table(
        [
            {
                "Field": field,
                "Value": str(value) if value is not None else "Missing",
            }
            for field, value in invoice_data.items()
        ]
    )

with json_tab:

    st.json(case.model_dump(mode="json"))

    st.download_button(
        "Download case JSON",
        data=case.model_dump_json(indent=2),
        file_name=f"case-{case.case_id}.json",
        mime="application/json",
    )

with audit_tab:

    for event in reversed(case.audit_log):

        with st.expander(
            f"{event['event_type']} | {event['timestamp']}"
        ):
            st.json(event)

    st.download_button(
        "Download audit log",
        data=json.dumps(case.audit_log, indent=2),
        file_name=f"audit-{case.case_id}.json",
        mime="application/json",
    )

with history_tab:

    st.dataframe(
        [
            {
                "Case ID": item.case_id[:8],
                "Vendor": item.invoice.vendor_name,
                "Amount": str(item.invoice.amount),
                "Confidence": item.confidence_score,
                "Risk": item.risk_level.value if item.risk_level else None,
                "Status": item.workflow_status.value,
            }
            for item in st.session_state.cases
        ],
        hide_index=True,
        use_container_width=True,
    )
