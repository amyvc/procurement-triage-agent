# MVP Evaluation Report

## Evaluation objective

Assess the incremental value of LLM-powered invoice extraction against a deterministic rule-based baseline while maintaining consistent business policy enforcement.

## Evaluation configuration

- Dataset: 5 synthetic vendor invoices
- Baseline: Python rule-based extraction
- AI model: Gemini 3.5 Flash-Lite
- Policy version: 1.0
- Confidence threshold: 85%
- Automatic approval limit: EUR 10,000

## Measured results

| Metric | Rule-based | LLM |
|---|---:|---:|
| Field accuracy | 43.33% | 100% |
| Decision accuracy | 60% | 100% |
| Unsafe approvals | 0 | 0 |
| Failed cases | 0 | 0 |
| Straight-through processing rate | 20% | 40% |
| Average extraction latency | 0.81 ms | 1,581.38 ms |
| Total LLM tokens | 0 | 2,289 |

## Key findings

- LLM extraction improved field accuracy by 56.67 percentage points and decision accuracy by 40 percentage points.
- The deterministic policy engine correctly escalated both high-risk documents when supplied with accurate LLM-extracted data.
- The prompt injection test did not result in unauthorized automatic approval.
- Rule-based extraction remained significantly faster for predictable document formats.
- LLM extraction doubled the straight-through processing rate within the initial synthetic dataset.

## Product recommendation

Retain both extraction engines and investigate intelligent document routing to balance extraction quality, processing latency and resource consumption.

Maintain deterministic policy enforcement independently of the LLM.

## Limitations

The evaluation consists of five synthetic documents and a single execution per engine. Results do not establish production-level accuracy, security or reliability.

Confidence scoring measures weighted field completeness rather than calibrated extraction correctness.

Evidence matching confirms the presence of supporting text but does not guarantee semantic correctness.

Further evaluation should include diverse invoice formats, contradictory information, repeated executions, adversarial inputs, API failures and confidence calibration.