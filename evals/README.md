# ResolveAI — AI Reliability and Evaluation

## Objective

Improve the testability and reliability of the AI analysis module and establish a reproducible baseline for LLM classification accuracy, fallback behaviour and response latency.

## Engineering Improvements

- Lazy initialization of the Gemini client.
- Client caching using `functools.lru_cache` to avoid unnecessary client creation.
- Removal of the import-time API key requirement.
- Separation of application and development dependencies.
- Parameterized unit tests for structured output validation.
- JSON parsing and malformed response tests.
- Business-rule guardrail testing.
- Mock-based client caching and failure-handling tests.
- Golden evaluation dataset with 10 synthetic IT incidents.
- Automated evaluation with separate Gemini and fallback tracking.
- Per-incident latency measurement and structured evaluation reporting.

## Unit Test Results

| Metric | Result |
|---|---:|
| Total tests | 34 |
| Passed | 34 |
| Failed | 0 |
| Pass rate | 100% |
| Execution time | 1.59 seconds |
| External API calls required | 0 |

One dependency deprecation warning was reported by the AnyIO pytest plugin.

### Test Coverage Areas

- Valid and invalid JSON responses.
- Missing required fields.
- Null and empty field values.
- Valid and invalid priority classifications.
- Incident status enforcement.
- Gemini client caching.
- Fallback behaviour during simulated API failures.

## Live Evaluation Results

The evaluation was conducted using 10 manually labelled synthetic IT incidents covering different incident categories and priority levels.

| Metric | Result |
|---|---:|
| Total incidents | 10 |
| Gemini responses | 8 |
| Fallback responses | 2 |
| Unhandled evaluation errors | 0 |
| Gemini category accuracy | 100% (8/8) |
| Gemini priority accuracy | 100% (8/8) |
| Gemini joint accuracy | 100% (8/8) |
| Overall category accuracy | 90% |
| Overall priority accuracy | 80% |
| Overall joint accuracy | 80% |
| End-to-end LLM joint success | 80% |
| Fallback rate | 20% |
| Average response latency | 26.38 seconds |
| Average Gemini-only latency | 32.79 seconds |
| Maximum response latency | 114.14 seconds |

Joint accuracy requires both the predicted category and priority to match the expected values.

Gemini-only accuracy excludes fallback responses, while overall accuracy includes both Gemini and fallback responses.

## Key Findings

1. Gemini correctly classified the category and priority of all eight incidents that received successful Gemini responses.
2. Two incidents required rule-based fallback processing due to Gemini HTTP 503 UNAVAILABLE errors caused by high model demand.
3. The existing fallback mechanism allowed the evaluation to complete without unhandled errors despite external API failures.
4. Both fallback responses underestimated incident priority.
5. A critical ransomware incident was incorrectly classified as a high-priority application issue.
6. Response latency varied significantly, with a maximum of 114.14 seconds.
7. Although Gemini achieved 100% classification accuracy on successful responses, overall joint accuracy was only 80%.

These findings demonstrate why model accuracy alone is insufficient for evaluating the reliability of an AI-powered application.

## Reproducing the Evaluation

### Prerequisites

- Python
- uv package manager
- Valid Gemini API key for live evaluation

### Install Dependencies

Run the following command from the repository root:

```bash
uv pip install -r requirements-dev.txt
```

The development requirements file includes the existing application dependencies and pytest.

### Run Automated Tests

```bash
uv run python -m pytest tests -v
```

The automated tests do not require a Gemini API key or external API calls.

### Configure the Gemini API Key

Configure the following environment variable through a local `.env` file:

```env
GEMINI_API_KEY=your_api_key_here
```

Never commit actual API credentials to version control.

### Run Live Evaluation

```bash
uv run python -m evals.run_eval
```

The evaluation runner processes the golden dataset, compares predicted classifications against expected values, tracks response sources and measures response latency.

Evaluation results are saved to:

```text
evals/eval_results.json
```

## File Structure

```text
Resolve_AI/
├── Backend/
│   └── ai_analyzer.py
├── tests/
│   ├── test_ai_analyzer.py
│   └── test_ai_reliability.py
├── evals/
│   ├── golden_dataset.json
│   ├── run_eval.py
│   ├── eval_results.json
│   └── README.md
├── requirements.txt
└── requirements-dev.txt
```

## Limitations

- Small, manually labelled synthetic dataset.
- Results are based on a single live evaluation run.
- No RAG knowledge context was supplied during evaluation.
- Root cause and resolution quality were not scored.
- Fallback causes were identified through console logs but are not captured in the structured evaluation report.
- Latency measurements may vary depending on API availability, network conditions and model demand.
- Automated tests validate selected application behaviours rather than the complete production system.
- Results should not be interpreted as production-level accuracy or reliability guarantees.

## Future Improvements

The following improvements are intentionally outside the scope of this contribution and can be implemented separately.

### Advanced RAG Evaluation

- Retrieval relevance measurement.
- Context precision and recall.
- Response faithfulness and groundedness.
- Root cause and resolution quality evaluation.

### CI/CD Integration

- Automated unit testing on commits and pull requests.
- Scheduled LLM evaluation runs.
- Regression detection and evaluation quality thresholds.

### LLM Observability

- Structured error tracking.
- Token usage monitoring.
- API cost monitoring.
- Fallback frequency tracking.
- Response latency monitoring.

### Latency Optimization

- Request timeout management.
- Retry strategies with exponential backoff.
- Response latency benchmarking.
- Performance optimization.

### Fallback Reliability

- Improved incident category classification.
- Better priority estimation.
- Critical security incident handling.
- Consistent output validation across response sources.

### Evaluation Dataset Expansion

- Larger and more diverse incident datasets.
- Ambiguous and adversarial inputs.
- Additional edge cases.
- Repeated evaluation runs to measure consistency.

## Conclusion

This contribution establishes an initial foundation for measurable AI reliability within ResolveAI through automated testing, structured evaluation and failure analysis.

The evaluation highlights the importance of measuring not only successful LLM responses but also fallback accuracy, external service failures and response latency.

Rather than treating successful response generation as proof of reliability, this contribution introduces a reproducible approach to understanding how the AI analysis module behaves under both normal and failure conditions.

The identified limitations provide a clear direction for future contributions involving advanced RAG evaluation, CI/CD, observability and performance optimization.