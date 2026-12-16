"""Check a CalcBasis MCP endpoint with the official MCP Python SDK client.

    uv run python scripts/official_client_check.py https://staging-mcp.calcbasis.com/mcp

The smoke test (mcp_smoke.mjs) speaks JSON-RPC by hand. This connects the way a real Python agent
does, reads the longest answers the server gives (every calculation in one list), and then reports
whether plain HTTP clients are let through to the server at all (an edge rule may block them by
their User-Agent before the request reaches the gateway).
"""

import asyncio
import json
import sys
import urllib.error
import urllib.request

from mcp import Client

URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8787/mcp"
MOCK = "--mock" in sys.argv
failed = False


def check(condition: bool, label: str, detail: object = "") -> None:
    global failed
    if condition:
        print(f"ok    {label}")
    else:
        failed = True
        print(f"FAIL  {label} {str(detail)[:400]}")


def data(result) -> dict:
    return json.loads(result.content[0].text)


async def sdk() -> None:
    async with Client(URL) as client:
        check(client.server_info.name == "calcbasis", "official client: initialize", client.server_info)
        check("describe_calculation" in (client.instructions or ""), "official client: receives the instructions")
        tools = (await client.list_tools()).tools
        check(len(tools) == 6, "official client: lists 6 tools", [t.name for t in tools])
        size = len(json.dumps([t.model_dump(mode="json") for t in tools]))
        print(f"      tools/list is {size} bytes")
        ping = data(await client.call_tool("ping", {}))
        check(ping.get("status") == "ok", "official client: ping", ping)
        if MOCK:
            return
        # The longest answers: every calculation, 50 at a time, then one full description.
        listing = await client.call_tool("search_calculations", {"query": "", "limit": 50})
        found = data(listing)
        check(len(found.get("calculations", [])) == 50, "official client: reads a list of 50 calculations whole", found)
        print(f"      that answer is {len(listing.content[0].text)} bytes")
        described = await client.call_tool("describe_calculation", {"calculation_id": "mechanical/B-02-long"})
        check(bool(data(described).get("inputs")), "official client: reads a full description")
        print(f"      that answer is {len(described.content[0].text)} bytes")


def plain(user_agent: str | None) -> str:
    """POST one initialize request without the SDK. Returns the HTTP status, or the error."""
    body = json.dumps(
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2025-06-18",
                "capabilities": {},
                "clientInfo": {"name": "plain", "version": "0"},
            },
        }
    ).encode()
    headers = {"content-type": "application/json", "accept": "application/json, text/event-stream"}
    if user_agent:
        headers["user-agent"] = user_agent
    try:
        with urllib.request.urlopen(urllib.request.Request(URL, data=body, headers=headers), timeout=30) as response:
            response.read()
            return str(response.status)
    except urllib.error.HTTPError as error:
        return f"{error.code} {error.read()[:120]!r}"
    except Exception as error:  # noqa: BLE001 - the point is to report whatever happens
        return f"{type(error).__name__}: {error}"


asyncio.run(sdk())

# Not every client sends a browser-like User-Agent. Each of these must reach the server.
for label, agent in [
    ("Python urllib default", None),
    ("python-requests", "python-requests/2.32.3"),
    ("curl", "curl/8.5.0"),
    ("Go", "Go-http-client/2.0"),
    ("node", "node"),
]:
    status = plain(agent)
    check(status == "200", f"plain HTTP client is let through: {label}", status)

print("FAILED" if failed else "passed")
sys.exit(1 if failed else 0)
