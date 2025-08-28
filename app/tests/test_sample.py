from __future__ import annotations
import json
from app.schemas import OptimizationRequest, Context, Telemetry

def test_shape():
    req = OptimizationRequest(
        request_id="req-001",
        application="myOnsite Healthcare",
        prompt="Summarize the patient record and suggest next tests.",
        context=Context(
            user_role="clinician",
            task_type="summary_and_recommend",
            constraints={"max_tokens": 256},
            history=[{"prompt":"p","response":"r","latency_ms":180,"label":"ok"}]
        ),
        telemetry=Telemetry(avg_latency_ms=220, avg_tokens=900, model="gpt-4o")
    )
    data = req.model_dump()
    assert data["application"] == "myOnsite Healthcare"
    assert "constraints" in data["context"]
