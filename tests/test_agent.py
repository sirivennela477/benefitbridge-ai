"""Claude request/response contract is tested with a fake provider, not live billing."""
import os
import unittest
from unittest.mock import AsyncMock, patch
from app.agent import claude_agent
from app.mcp_client import BenefitsTools

class Response:
    def __init__(self, data): self.data = data
    def raise_for_status(self): pass
    def json(self): return self.data

class AgentContractTests(unittest.IsolatedAsyncioTestCase):
    async def test_claude_tool_round_trip(self):
        tools = AsyncMock()
        tools.trace = [{"tool": "search_policy", "status": "success"}]
        tools.schemas.return_value = [{"name": "search_policy", "description": "Search", "input_schema": {"type":"object"}}]
        tools.call.return_value = {"matches": [{"id": "OAK-102", "text": "$40 specialist copay"}]}
        client = AsyncMock()
        client.post.side_effect = [
            Response({"content":[{"type":"tool_use", "id":"tool-1", "name":"search_policy", "input":{"query":"specialist"}}], "usage":{"input_tokens":25, "output_tokens":10}}),
            Response({"content":[{"type":"text", "text":"The specialist copay is $40 [OAK-102]."}], "usage":{"input_tokens":30, "output_tokens":12}}),
        ]
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY":"fake-test-key", "ANTHROPIC_MODEL":"fake-test-model"}):
            with patch("app.agent.httpx.AsyncClient") as factory:
                factory.return_value.__aenter__.return_value = client
                answer, usage = await claude_agent("specialist copay", tools)
        self.assertIn("OAK-102", answer)
        self.assertEqual(usage, {"input_tokens":55, "output_tokens":22})
        tools.call.assert_awaited_once_with("search_policy", {"query":"specialist"})
        second = client.post.call_args.kwargs["json"]["messages"]
        self.assertEqual(second[-1]["content"][0]["tool_use_id"], "tool-1")

    async def test_unapproved_tool_is_never_executed(self):
        session = AsyncMock()
        tools = BenefitsTools(session)
        with self.assertRaises(ValueError):
            await tools.call("dump_all_claims", {})
        session.call_tool.assert_not_called()

    async def test_user_cannot_supply_tenant_argument(self):
        session = AsyncMock()
        tools = BenefitsTools(session)
        with self.assertRaises(ValueError):
            await tools.call("lookup_claim", {"claim_id":"CLM-2001", "tenant":"cedar"})
        session.call_tool.assert_not_called()
