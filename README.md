# Auto-Prompt Engineering System (Python Scaffold)

This repository provides a **production-ready scaffold** (not a full implementation) for a high-scale auto-prompt
engineering platform as described in your assessment. It is structured for clarity, testability, and incremental
replacement of heuristics with ML/RL as you iterate.

## Key Features
- **FastAPI** service exposing `/optimize` for prompt optimization and `/health` for health checks.
- **Failure detection** module with pluggable model interface (starts rule-based; swap in transformers later).
- **Prompt optimizer** with candidate generation: compression, hallucination mitigation, and guardrail insertion.
- **Ranking** via lightweight **epsilon-greedy contextual bandit** (pluggable policy interface).
- **A/B testing** utilities for experiment creation, assignment, and outcome logging.
- **Monitoring hooks** (Prometheus-compatible; no-op fallback if lib not installed).
- **Schema** closely aligned with the JSON output example in the assessment.
- **Sandbox safety checks** stubs for automated policy validation.
- **Unit test** illustrating the expected response shape.

> ⚠️ This is a scaffold. Swap the rule-based heuristics and dummy bandit with your actual models and infra.
> The code runs with pure-Python fallbacks; advanced features require the packages in `requirements.txt`.

## Quick Start

```bash
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# run API
uvicorn app.main:app --reload --port 8000
```

### Example Request
```bash
curl -X POST http://localhost:8000/optimize \
  -H "Content-Type: application/json" \
  -d '{
    "request_id": "req-123",
    "application": "myOnsite Healthcare",
    "prompt": "Summarize the patient record and suggest next tests",
    "context": {
      "user_role": "clinician",
      "task_type": "summary_and_recommend",
      "constraints": {"max_tokens": 512, "style": "concise"},
      "history": [
        {"prompt":"...", "response":"...", "latency_ms": 180, "label":"ok"}
      ]
    },
    "telemetry": {"avg_latency_ms": 220, "avg_tokens": 900}
  }'
```

### Example Response (abridged)
See `app/tests/sample_response.json` for a complete example.

## Project Structure
```
app/
  main.py                # FastAPI service
  schemas.py             # Pydantic models
  failure_detector.py    # Failure detection (rule-based + pluggable ML)
  prompt_optimizer.py    # Candidate generation + heuristics
  rl/bandit.py           # Epsilon-greedy contextual bandit
  ab_testing.py          # Experiment framework (in-memory)
  monitoring.py          # Prometheus hooks
  sandbox.py             # Safety checks stubs
  utils.py               # Token count, compression, etc.
  tests/test_sample.py   # Minimal unit test
requirements.txt
```

## Notes on Scale Targets
- Replace the in-memory stores with **Redis/Postgres/Kafka**.
- Batch inference via **ONNX/TorchScript** and **ray/Modal** for concurrency.
- Stream processing via **Flink/Spark/Kafka Streams** for 100k+/min logs.
- Use **async** I/O, **uvloop**, and **orjson** to meet <50ms detection latency.
- Deploy with **k8s**, **HPA**, **PodDisruptionBudgets** for 99.95% SLO.
