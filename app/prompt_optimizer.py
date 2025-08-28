from __future__ import annotations
import uuid
from typing import Any, Dict, List
from .utils import rough_token_count, compress_bullets, add_guardrails
from .schemas import CandidatePrompt

class PromptOptimizer:
    def __init__(self, token_limit: int = 4096):
        self.token_limit = token_limit

    def generate_candidates(self, prompt: str, context: Dict[str, Any]) -> List[CandidatePrompt]:
        constraints = context.get("constraints", {})
        max_tokens = int(constraints.get("max_tokens", min(1024, self.token_limit // 2)))

        # Candidate 1: Compressed content
        compressed = compress_bullets(prompt, max_tokens=max_tokens)
        c1 = CandidatePrompt(
            id=str(uuid.uuid4()),
            prompt=compressed,
            rationale="Compressed to fit token budget while preserving salient points as bullet items.",
            estimated_tokens=rough_token_count(compressed),
            risk_score=0.2,
        )

        # Candidate 2: Guardrails
        guarded = add_guardrails(prompt)
        c2 = CandidatePrompt(
            id=str(uuid.uuid4()),
            prompt=guarded,
            rationale="Added guardrails to reduce hallucinations and enforce format/limits.",
            estimated_tokens=rough_token_count(guarded),
            risk_score=0.15,
        )

        # Candidate 3: Structured output schema
        schema_hint = (
            "\n\n[Output Format]\n"
            "{\n  \"summary\": \"...\",\n  \"recommendations\": [\"...\"] ,\n  \"citations\": [\"url\"],\n  \"uncertainty\": \"low|medium|high\"\n}"
        )
        structured = prompt.strip() + schema_hint
        c3 = CandidatePrompt(
            id=str(uuid.uuid4()),
            prompt=structured,
            rationale="Specified structured JSON output to improve evaluability and reduce drift.",
            estimated_tokens=rough_token_count(structured),
            risk_score=0.25,
        )

        return [c1, c2, c3]
