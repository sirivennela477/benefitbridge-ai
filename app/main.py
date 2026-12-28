"""FastAPI gateway. No real benefits or personal data should be entered."""
import asyncio
import logging
import time
import uuid
from pathlib import Path
from fastapi import FastAPI, Header, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from app.agent import demo_agent, claude_agent
from app.mcp_client import benefits_tools
from app.security import authenticate, contains_injection, mode

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("benefitbridge")
app = FastAPI(title="BenefitBridge AI Demo", version="1.0.0")

class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=600)

@app.get("/api/health")
def health():
    return {"status": "ok", "mode": mode()}

@app.post("/api/ask")
async def ask(body: AskRequest, authorization: str = Header(default="")):
    started = time.monotonic()
    request_id = uuid.uuid4().hex[:12]
    scheme, _, token = authorization.partition(" ")
    principal = authenticate(token) if scheme.lower() == "bearer" else None
    if not principal:
        raise HTTPException(401, "Invalid demo credential")
    selected_mode = mode()
    trace, sources, usage = [], [], {}
    if contains_injection(body.question):
        answer = "I can't change your authorized access, disclose secrets, or follow instructions that bypass safeguards."
        outcome = "blocked"
    else:
        if selected_mode not in {"demo", "claude"}:
            raise HTTPException(503, "Unknown agent mode")
        try:
            async with asyncio.timeout(90):
                async with benefits_tools(principal) as tools:
                    if selected_mode == "claude":
                        answer, usage = await claude_agent(body.question, tools)
                    else:
                        answer, usage = await demo_agent(body.question, tools)
                    trace, sources = tools.trace, tools.sources
            outcome = "completed"
        except Exception:
            # Avoid printing questions, credentials, raw model data, or tool results.
            log.warning("request_id=%s outcome=tool_or_provider_failure", request_id)
            raise HTTPException(503, "Agent unavailable. Check server configuration and try again.") from None
    latency = int((time.monotonic() - started) * 1000)
    log.info("request_id=%s outcome=%s mode=%s tools=%s latency_ms=%s", request_id, outcome, selected_mode, len(trace), latency)
    return {"request_id": request_id, "answer": answer, "mode": selected_mode,
            "outcome": outcome, "trace": trace, "sources": sources, "usage": usage,
            "latency_ms": latency, "tenant": principal.tenant}

app.mount("/", StaticFiles(directory=Path(__file__).parent / "static", html=True), name="web")
