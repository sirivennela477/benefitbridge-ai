"""Read-only MCP tool server. Tenant is fixed by the trusted API process."""
import os
import re
from mcp.server.fastmcp import FastMCP
from app.data import POLICIES, CLAIMS

mcp = FastMCP("Fictional Benefits System")
TENANT = os.environ.get("BENEFITS_TENANT", "")

def authorized_tenant() -> str:
    if TENANT not in POLICIES:
        raise PermissionError("No authorized tenant")
    return TENANT

@mcp.tool()
def search_policy(query: str) -> dict:
    """Search the authenticated tenant's benefits policy passages. Read only."""
    tenant = authorized_tenant()
    words = set(re.findall(r"[a-z]+", query.lower()[:600]))
    ranked = []
    for policy in POLICIES[tenant]:
        score = len(words.intersection(policy["tags"]))
        if score:
            ranked.append((score, policy))
    ranked.sort(key=lambda item: (-item[0], item[1]["id"]))
    return {"matches": [{k: v for k, v in policy.items() if k != "tags"} for _, policy in ranked[:2]]}

@mcp.tool()
def lookup_claim(claim_id: str) -> dict:
    """Return minimal fictional status for a claim in the authenticated tenant."""
    tenant = authorized_tenant()
    claim_id = claim_id.upper().strip()
    if not re.fullmatch(r"CLM-\d{4}", claim_id):
        return {"found": False}
    claim = CLAIMS[tenant].get(claim_id)
    # Same response for a missing claim and another tenant's claim.
    return {"found": True, "claim": claim} if claim else {"found": False}

if __name__ == "__main__":
    mcp.run(transport="stdio")
