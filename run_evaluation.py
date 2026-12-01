
import json
from pathlib import Path

from src.evaluation import evaluate_document, summarize_results


dataset = json.loads(
    Path("data/evaluation_invoices.json")
    .read_text(encoding="utf-8")
)

report = {}

for mode in ["RULE_BASED", "LLM"]:

    print(f"\nEvaluating {mode}...\n")

    results = []

    for test_case in dataset:

        result = evaluate_document(test_case, mode)
        results.append(result)

        print(
            f"{result['test_id']} | "
            f"Accuracy: {result['field_accuracy']}% | "
            f"Decision: {result['actual_status']} | "
            f"Correct: {result['decision_correct']}"
        )

    summary = summarize_results(results)

    report[mode] = {
        "summary": summary,
        "results": results,
    }

    print(json.dumps(summary, indent=2))

Path("data/evaluation_results.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8",
)

print("\nEvaluation report saved successfully.")
