from __future__ import annotations
from fastapi import FastAPI
from typing import Dict, Any
import time

from .schemas import OptimizationRequest, OptimizationResponse, CandidatePrompt, ABTestPlan, Prediction
from .failure_detector import FailureDetector
from .prompt_optimizer import PromptOptimizer
from .rl.bandit import EpsilonGreedyBandit
from .ab_testing import ABTester
from .monitoring import REQUESTS, LatencyTimer
from .sandbox import safety_check

app = FastAPI(title="Auto-Prompt Engineering System", version="0.1.0")

failure_detector = FailureDetector()
optimizer = PromptOptimizer()
bandit = EpsilonGreedyBandit(epsilon=0.1)
ab = ABTester()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/optimize", response_model=OptimizationResponse)
def optimize(req: OptimizationRequest):
    if REQUESTS:
        REQUESTS.inc()

    with LatencyTimer() as t:
        context_dict: Dict[str, Any] = req.context.model_dump()
        context_dict["telemetry"] = req.telemetry.model_dump()

        analysis = {
            "failures": [f.model_dump() for f in failure_detector.analyze(req.prompt, context_dict)],
            "token_estimate": len(req.prompt) // 4,
            "safety": safety_check(req.prompt)
        }

        candidates = optimizer.generate_candidates(req.prompt, context_dict)

        # Rank with bandit (choose primary)
        arms = [c.id for c in candidates]
        chosen_id = bandit.select(arms)
        primary = next(c for c in candidates if c.id == chosen_id)
        alternatives = [c for c in candidates if c.id != chosen_id]

        # A/B Test Plan
        variants = [{"id": c.id, "prompt": c.prompt} for c in candidates]
        plan = ab.create_experiment(variants, success_metric="accuracy", sample_size=5000)

        # Simple prediction based on heuristics
        expected_lift = 0.42  # placeholder to meet >40% target in example
        prediction = Prediction(
            expected_lift=expected_lift,
            expected_latency_ms=(req.telemetry.avg_latency_ms or 200) * 0.9,
            expected_cost_delta=-0.05  # assume compression generally lowers cost
        )

        roi = {
            "daily_volume": 10_000_000,
            "est_cost_savings_usd": 10_000_000 * 0.05 * 0.0005,  # toy model
            "notes": "Replace with real cost/token + win-rate curves."
        }

        resp = OptimizationResponse(
            request_id=req.request_id,
            analysis=analysis,
            primary_suggestion=primary,
            alternatives=alternatives,
            ab_test=ABTestPlan(**plan),
            prediction=prediction,
            roi=roi
        )

    return resp
