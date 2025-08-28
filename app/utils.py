from __future__ import annotations
from typing import List, Tuple

def rough_token_count(text: str) -> int:
    # heuristic: ~1 token per 4 chars (en), fallback to whitespace length
    if not text:
        return 0
    ws = len(text.split())
    chars = len(text)
    return max(ws, chars // 4)

def compress_bullets(text: str, max_tokens: int) -> str:
    # naive compression: split sentences, keep top-N, trim
    parts = [p.strip() for p in text.replace("\n", " ").split(".") if p.strip()]
    out: List[str] = []
    for p in parts:
        if rough_token_count(" ".join(out) + " " + p) <= max_tokens:
            out.append("- " + p)
        else:
            break
    if not out:
        return text[: max_tokens * 4]
    return "\n".join(out)

def add_guardrails(prompt: str) -> str:
    rails = (
        "\n\n[Guardrails]\n"
        "- Cite sources when uncertain.\n"
        "- If data is missing, ask a clarifying question before answering.\n"
        "- Never fabricate patient data or lab results.\n"
        "- Keep output under specified token limit and required format."
    )
    return prompt.strip() + rails
