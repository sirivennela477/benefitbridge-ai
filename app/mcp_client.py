"""Actual MCP stdio transport, using an isolated child per authorized request."""
import sys
import json
from contextlib import asynccontextmanager
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from app.security import Principal

ROOT = Path(__file__).resolve().parent.parent
ALLOWED_TOOLS = {"search_policy", "lookup_claim"}

class BenefitsTools:
    def __init__(self, session: ClientSession):
        self.session = session
        self.trace = []
        self.sources = []

    async def schemas(self) -> list[dict]:
        response = await self.session.list_tools()
        return [{"name": tool.name, "description": tool.description or "", "input_schema": tool.inputSchema}
                for tool in response.tools if tool.name in ALLOWED_TOOLS]

    async def call(self, name: str, arguments: dict) -> dict:
        if name not in ALLOWED_TOOLS or not isinstance(arguments, dict):
            raise ValueError("Unapproved MCP tool")
        expected = {"query"} if name == "search_policy" else {"claim_id"}
        if set(arguments) != expected or any(not isinstance(v, str) or len(v) > 600 for v in arguments.values()):
            raise ValueError("Invalid tool arguments")
        result = await self.session.call_tool(name, arguments)
        if result.isError:
            raise RuntimeError("MCP tool failed")
        data = result.structuredContent
        if data is None and len(result.content) == 1 and result.content[0].type == "text":
            data = json.loads(result.content[0].text)
        if not isinstance(data, dict):
            raise RuntimeError("Unexpected tool response")
        self.trace.append({"tool": name, "status": "success"})
        if name == "search_policy":
            for item in data.get("matches", []):
                self.sources.append({"id": item["id"], "title": item["title"], "excerpt": item["text"]})
        elif data.get("found"):
            claim = data["claim"]
            self.sources.append({"id": claim["id"], "title": "Fictional claim status", "excerpt": claim["status"]})
        return data

@asynccontextmanager
async def benefits_tools(principal: Principal):
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "app.mcp_server"],
        env={"BENEFITS_TENANT": principal.tenant},
        cwd=ROOT,
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            yield BenefitsTools(session)
