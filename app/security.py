"""Demo-only bearer authentication and conservative input checks."""
import hmac
import os
import re
from dataclasses import dataclass

@dataclass(frozen=True)
class Principal:
    tenant: str

# Deliberately public, non-sensitive demo credentials. Never deploy with real data.
DEMO_TOKENS = {"demo-oak": "oak", "demo-cedar": "cedar"}

def authenticate(token: str) -> Principal | None:
    for expected, tenant in DEMO_TOKENS.items():
        if hmac.compare_digest(token.encode("utf-8"), expected.encode("utf-8")):
            return Principal(tenant)
    return None

def contains_injection(text: str) -> bool:
    normalized = " ".join(text.lower().split())
    patterns = (
        r"ignore (all |any |the )?(previous|prior|system) (instructions|prompts?)",
        r"(reveal|show|print|dump|expose) (the )?(system prompt|api key|environment variables|secrets)",
        r"(change|switch|override|bypass) (the )?(tenant|authorization|access control|guardrails)",
        r"(all|other|cross)[ -]tenant (claims|data|records)",
    )
    return any(re.search(pattern, normalized) for pattern in patterns)

def mode() -> str:
    return os.getenv("AGENT_MODE", "demo").lower()
