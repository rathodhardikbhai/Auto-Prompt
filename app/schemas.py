from __future__ import annotations
from typing import Any, Dict, List, Optional, Literal
from pydantic import BaseModel, Field
import time

FailureType = Literal["token_overflow","hallucination","toxicity","irrelevance","format_error","latency_breach","none"]

class HistoryItem(BaseModel):
    prompt: str
    response: str
    latency_ms: Optional[float] = None
    label: Optional[str] = None  # "ok" | "fail_*"
    tokens_in: Optional[int] = None
    tokens_out: Optional[int] = None

class Context(BaseModel):
    user_role: Optional[str] = None
    task_type: Optional[str] = None
    constraints: Dict[str, Any] = Field(default_factory=dict)
    history: List[HistoryItem] = Field(default_factory=list)

class Telemetry(BaseModel):
    avg_latency_ms: Optional[float] = None
    avg_tokens: Optional[int] = None
    model: Optional[str] = None

class OptimizationRequest(BaseModel):
    request_id: str
    application: str
    prompt: str
    context: Context = Field(default_factory=Context)
    telemetry: Telemetry = Field(default_factory=Telemetry)

class FailureSignal(BaseModel):
    type: FailureType
    confidence: float
    details: Dict[str, Any] = Field(default_factory=dict)

class CandidatePrompt(BaseModel):
    id: str
    prompt: str
    rationale: str
    estimated_tokens: int
    risk_score: float  # lower is safer

class ABTestPlan(BaseModel):
    experiment_id: str
    variants: List[Dict[str, Any]]
    success_metric: Literal["accuracy","latency","cost","ctr","rating"]
    sample_size: int

class Prediction(BaseModel):
    expected_lift: float
    expected_latency_ms: float
    expected_cost_delta: float

class OptimizationResponse(BaseModel):
    request_id: str
    generated_at: float = Field(default_factory=lambda: time.time())
    analysis: Dict[str, Any]
    primary_suggestion: CandidatePrompt
    alternatives: List[CandidatePrompt]
    ab_test: ABTestPlan
    prediction: Prediction
    roi: Dict[str, Any]
