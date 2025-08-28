from __future__ import annotations
from typing import Dict, Any, List
from .utils import rough_token_count
from .schemas import FailureSignal

# Rule-based fallback detector. Swap with ML model (transformers) in production.
class FailureDetector:
    def __init__(self, token_limit: int = 4096, latency_threshold_ms: float = 1000.0):
        self.token_limit = token_limit
        self.latency_threshold_ms = latency_threshold_ms

    def analyze(self, prompt: str, context: Dict[str, Any]) -> List[FailureSignal]:
        signals: List[FailureSignal] = []

        # Token overflow heuristic
        tok = rough_token_count(prompt)
        if tok > self.token_limit * 0.9:
            signals.append(FailureSignal(type="token_overflow", confidence=0.95, details={"tokens": tok}))

        # Hallucination heuristic: look for hedge-y patterns from history labels
        hist = context.get("history", [])
        halluc_flags = sum(1 for h in hist if h.get("label","").startswith("fail_hallucination"))
        if halluc_flags >= 1:
            signals.append(FailureSignal(type="hallucination", confidence=min(0.6 + 0.1*halluc_flags, 0.95), details={"history_flags": halluc_flags}))

        # Latency breach from telemetry
        tel = context.get("telemetry", {})
        avg_lat = tel.get("avg_latency_ms")
        if isinstance(avg_lat, (int,float)) and avg_lat > self.latency_threshold_ms:
            signals.append(FailureSignal(type="latency_breach", confidence=0.9, details={"avg_latency_ms": avg_lat}))

        if not signals:
            signals.append(FailureSignal(type="none", confidence=0.6, details={}))

        return signals
