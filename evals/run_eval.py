
import json
import time
from pathlib import Path
from unittest.mock import patch

from Backend import ai_analyzer


EVAL_DIR = Path(__file__).resolve().parent

dataset = json.loads(
    (EVAL_DIR / "golden_dataset.json").read_text(
        encoding="utf-8"
    )
)

results = []

category_correct = 0
priority_correct = 0
joint_correct = 0
fallback_count = 0
error_count = 0
llm_count = 0

print("\n===== ResolveAI Evaluation =====\n")

for case in dataset:

    incident = {
        "title": case["title"],
        "description": case["description"]
    }

    start = time.perf_counter()

    try:
        with patch.object(
            ai_analyzer,
            "generate_knowledge_fallback",
            wraps=ai_analyzer.generate_knowledge_fallback
        ) as fallback:

            prediction = ai_analyzer.analyze_with_ai(incident)
            used_fallback = fallback.called

        latency = round(time.perf_counter() - start, 2)

        category_match = (
            prediction["category"] == case["expected_category"]
        )

        priority_match = (
            prediction["priority"] == case["expected_priority"]
        )

        if used_fallback:
            fallback_count += 1
        else:
            llm_count += 1
            category_correct += int(category_match)
            priority_correct += int(priority_match)
            joint_correct += int(category_match and priority_match)

        record = {
            "id": case["id"],
            "expected_category": case["expected_category"],
            "predicted_category": prediction["category"],
            "expected_priority": case["expected_priority"],
            "predicted_priority": prediction["priority"],
            "category_correct": category_match,
            "priority_correct": priority_match,
            "source": "fallback" if used_fallback else "gemini",
            "latency_seconds": latency
        }

        results.append(record)

        print(f"\nIncident: {case['id']}")
        print(f"Category correct: {category_match}")
        print(f"Priority correct: {priority_match}")
        print(f"Source: {record['source']}")
        print(f"Latency: {latency}s")

    except Exception as exc:
        error_count += 1

        results.append({
            "id": case["id"],
            "source": "error",
            "error_type": type(exc).__name__,
            "latency_seconds": round(
                time.perf_counter() - start, 2
            )
        })

        print(f"Evaluation error: {type(exc).__name__}")


def accuracy(correct, total):
    return round(correct / total * 100, 2) if total else None


summary = {
    "total_incidents": len(dataset),
    "llm_responses": llm_count,
    "fallback_responses": fallback_count,
    "errors": error_count,
    "category_accuracy_percent": accuracy(
        category_correct, llm_count
    ),
    "priority_accuracy_percent": accuracy(
        priority_correct, llm_count
    ),
    "joint_accuracy_percent": accuracy(
        joint_correct, llm_count
    ),
    "end_to_end_llm_joint_success_percent": accuracy(
        joint_correct, len(dataset)
    ),
    "fallback_rate_percent": accuracy(
        fallback_count, len(dataset)
    ),
    "average_latency_seconds": round(
        sum(r["latency_seconds"] for r in results)
        / len(results), 2
    ) if results else None
}

report = {
    "summary": summary,
    "results": results
}

(EVAL_DIR / "eval_results.json").write_text(
    json.dumps(report, indent=4),
    encoding="utf-8"
)

print("\n===== FINAL EVALUATION REPORT =====")
print(json.dumps(summary, indent=4))
print("\nReport saved to evals/eval_results.json")
