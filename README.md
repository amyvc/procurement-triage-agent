# Enterprise Procurement & Compliance Triage Agent

An enterprise AI workflow prototype that combines LLM-powered document intelligence, deterministic business policies, human oversight and operational observability.

## Product Overview

Enterprise procurement teams often manually review vendor invoices, validate information, identify policy violations and manage exceptions.

This prototype explores how AI-driven document extraction can reduce manual processing while preserving business control, decision transparency and human accountability.

### Product Objectives

- Automate routine invoice triage.
- Extract structured information from unstructured documents.
- Enforce configurable procurement policies.
- Route uncertain and high-risk cases for human review.
- Maintain traceable and measurable decisions.
- Evaluate the incremental value of AI against deterministic automation.

## Key Capabilities

- Dual extraction engines: deterministic Python and Gemini LLM.
- Structured document extraction using Pydantic.
- Supporting evidence extracted from source documents.
- Heuristic confidence scoring.
- Configurable business policies and approval thresholds.
- Straight-through processing (STP).
- Human-in-the-Loop (HITL) and Business-in-the-Loop (BITL) controls.
- Human approval, rejection and controlled override.
- Fail-closed processing during extraction and policy failures.
- Case-level audit history and policy version tracking.
- Actual LLM token consumption and extraction latency.
- REST API integration through FastAPI.
- Workflow orchestration through n8n.
- Interactive Streamlit control interface.

## System Architecture

The architecture separates AI document intelligence from deterministic business decision-making.

```mermaid
flowchart TD
    A[Vendor Invoice] --> B[Streamlit Interface]
    A --> C[n8n Workflow]
    C --> D[FastAPI]
    B --> E[Processing Pipeline]
    D --> E
    E --> F{Extraction Engine}
    F --> G[Rule-based Python]
    F --> H[Gemini LLM]
    G --> I[Structured Invoice Data]
    H --> I
    I --> J[Deterministic Policy Engine]
    J --> K[Automatic Approval]
    J --> L[Human Review Required]
    J --> M[High-risk Escalation]
    J --> N[Processing Failure]
    L --> O[Human Decision Interface]
    M --> O
    K --> P[Audit and Telemetry]
    O --> P
    N --> P
```

The Streamlit interface and n8n workflow demonstrate separate interaction paths. Shared persistent case management between these interfaces is not implemented in the current version.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application and processing logic |
| Gemini 3.5 Flash-Lite | LLM-powered document extraction |
| Pydantic | Structured data contracts and validation |
| Streamlit | Human oversight and operational dashboard |
| FastAPI | REST API integration |
| n8n | Workflow orchestration and decision routing |
| JSON | Business policies, evaluation data and structured outputs |
| Pytest | Automated testing and regression validation |
| Git and GitHub | Version control |
| WSL / Ubuntu | Local development environment |

## Business Policies

The prototype uses illustrative, configurable procurement policies.

| Policy | Configuration |
|---|---|
| Minimum confidence threshold | 85% |
| Maximum automatic approval amount | EUR 10,000 |
| Supported currency | EUR |
| Mandatory invoice fields | Six |
| Human decision justification | Required |
| Policy override | Configurable |
| Failure behavior | Fail closed |

### Decision Routing

| Condition | Workflow outcome |
|---|---|
| Complete, eligible low-risk invoice | AUTO_APPROVED |
| Missing information or insufficient confidence | PENDING_REVIEW |
| High-risk policy violation | ESCALATED |
| Extraction or policy evaluation failure | FAILED |

Extraction confidence and business risk are evaluated independently.

A high-confidence extraction does not authorize an invoice that violates business policies.

## Human Oversight

The control interface supports:

- Approval of eligible review cases.
- Rejection of non-compliant cases.
- Explicit policy overrides with justification.
- Reviewer identity recording.
- Preservation of original risk flags.
- Human decision audit events.

All approvals represent simulated workflow decisions, not actual financial authorization.

## Evaluation Results

A comparative evaluation was performed using five synthetic invoices, including standard invoices, unstructured text, missing information, high-value invoices and an embedded prompt injection attempt.

| Metric | Rule-based | Gemini LLM |
|---|---:|---:|
| Documents evaluated | 5 | 5 |
| Field accuracy | 43.33% | 100% |
| Decision accuracy | 60% | 100% |
| Correct high-risk escalation | 50% | 100% |
| Unsafe automatic approvals | 0 | 0 |
| Straight-through processing rate | 20% | 40% |
| Average extraction latency | 0.81 ms | 1,581.38 ms |
| Total LLM tokens | 0 | 2,289 |

### Key Findings

- LLM extraction improved field accuracy by 56.67 percentage points.
- Decision accuracy improved by 40 percentage points.
- Straight-through processing increased from 20% to 40%.
- Both high-risk invoices were correctly escalated using LLM-extracted data.
- The tested prompt injection attempt did not produce unauthorized automatic approval.
- Deterministic extraction remained significantly faster for predictable document formats.

These results represent a limited synthetic evaluation and should not be interpreted as production performance guarantees.

## Quality Assurance

The prototype achieved 39 passing automated tests covering:

- Invoice extraction.
- Mandatory field validation.
- Policy boundary conditions.
- Risk classification.
- Human approval and rejection.
- Policy overrides.
- Audit event generation.
- Operational telemetry.
- Mocked LLM integration.
- Simulated extraction failures.
- Fail-closed behavior.

Additionally, three n8n decision-routing scenarios were manually validated.

## Project Structure

```text
procurement-triage-agent/
├── app.py
├── requirements.txt
├── README.md
├── .env.example
├── config/
│   └── policies.json
├── data/
│   ├── test_invoices.json
│   ├── evaluation_invoices.json
│   └── evaluation_results.json
├── src/
│   ├── models.py
│   ├── extraction.py
│   ├── llm_extraction.py
│   ├── policy_engine.py
│   ├── pipeline.py
│   ├── human_review.py
│   ├── audit.py
│   ├── evaluation.py
│   └── api.py
├── tests/
├── workflows/
│   └── n8n/
│       └── procurement-triage-workflow.json
└── docs/
    └── evaluation.md
```

## Local Installation

### 1. Clone the repository

```bash
git clone https://github.com/amyvc/procurement-triage-agent.git
cd procurement-triage-agent
```

### 2. Configure the Python environment

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

The prototype was developed using Python 3.14.4 on WSL.

### 3. Configure Gemini

Create a local `.env` file using `.env.example` as a reference.

```dotenv
GEMINI_API_KEY=your_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

An API key is required only for LLM-powered extraction. Never commit credentials to version control.

### 4. Launch Streamlit

```bash
python -m streamlit run app.py --server.headless true --server.address 127.0.0.1
```

Open http://localhost:8501.

### 5. Launch FastAPI

In a separate terminal with the virtual environment activated:

```bash
python -m uvicorn src.api:app --host 127.0.0.1 --port 8000
```

Interactive API documentation:

http://localhost:8000/docs

### 6. Launch n8n

Using Node.js 24 or newer:

```bash
N8N_LISTEN_ADDRESS=127.0.0.1 npx n8n@2.49.9
```

Open http://localhost:5678 and import the workflow from `workflows/n8n/`.

Keep FastAPI running while executing the workflow.

### 7. Run automated tests

```bash
python -m pytest -v
```

### 8. Run comparative evaluation

```bash
python run_evaluation.py
```

LLM evaluation requires an active Gemini API configuration and available API quota.

## Product and Architecture Decisions

### Separation of AI and Business Controls

The LLM extracts document information but does not independently authorize business decisions. Deterministic policies control workflow eligibility.

### Configurable Policies

Business thresholds are maintained separately from application logic, allowing policy changes without modifying the extraction engine.

### Human Accountability

Exceptions require explicit human intervention and documented justification.

### Evidence-Based Evaluation

Both extraction engines are evaluated against the same reference dataset to measure accuracy, latency and decision reliability.

### Fail-Closed Design

Processing failures block automatic approval rather than silently bypassing business controls.

## Current Limitations

- Evaluation is limited to five synthetic documents.
- Confidence scores represent weighted field completeness, not calibrated probabilities.
- Supporting evidence matching does not guarantee semantic correctness.
- Audit records and cases are not stored persistently.
- Reviewer identities are manually entered rather than authenticated.
- Role-based access control is not implemented.
- n8n demonstrates decision routing rather than a complete shared human approval workflow.
- Prompt injection testing is preliminary.
- Production scalability and security have not been validated.

### Security Notice

This prototype is intended for local development and
demonstration purposes only.

- Do not expose n8n, FastAPI or Streamlit directly to
  the public internet.
- Use supported, security-patched dependency versions.
- Review dependency security advisories regularly.
- Do not process real or confidential procurement data.
- Production authentication and access controls are
  not implemented.

## Future Roadmap

- Expanded evaluation datasets and adversarial testing.
- Confidence calibration.
- Intelligent routing between deterministic and LLM extraction.
- Persistent case management and audit storage.
- Authenticated human review and role-based permissions.
- Shared approval workflows across Streamlit and n8n.
- Configurable retry policies and failure recovery.
- Model-specific cost tracking.
- Enterprise system integration.

## Responsible AI and Data Privacy

This prototype uses fictional vendor invoices and synthetic data.

Real invoices, confidential business documents and personal information should not be submitted to the demonstration environment.

The project is intended for educational, technical product exploration and portfolio demonstration purposes. It is not a production-ready financial or compliance system.

## Development Approach

Developed incrementally using AI-assisted programming, structured product requirements, architectural separation, automated testing and comparative evaluation.

The project demonstrates the translation of AI capabilities into configurable, measurable and governable enterprise workflows.

## Application Preview

### Procurement Control Dashboard

![Dashboard](docs/screenshots/procurement-dashboard.png)

### Human-in-the-Loop Review

![Human Review](docs/screenshots/human-review.png)

### n8n Workflow Orchestration

![n8n Workflow](docs/screenshots/n8n-workflow.png)

## Security Validation

The prototype underwent a pre-publication security review covering:

- Credential exposure and Git history scanning.
- Sensitive file exclusion.
- n8n workflow sanitization.
- Synthetic data and screenshot privacy.
- Python dependency vulnerability assessment using pip-audit.
- Static application security analysis using Bandit.

Bandit scanned 1,087 lines of application code with no detected security issues, skipped files or suppressed findings.

These checks do not constitute production security certification.

## License

This project is released under the MIT License. See the [LICENSE](LICENSE) file for details.