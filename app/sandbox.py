from __future__ import annotations
from typing import Dict, Any

DISALLOWED = ["PHI:", "social security", "credit card", "password"]

def safety_check(prompt: str) -> Dict[str, Any]:
    flags = [w for w in DISALLOWED if w.lower() in prompt.lower()]
    return {
        "passed": len(flags) == 0,
        "flags": flags,
        "notes": "Basic static check; replace with policy engine in production."
    }
