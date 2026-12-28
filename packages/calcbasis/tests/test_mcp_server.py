"""The local stdio MCP server: same tools and wire format as the hosted gateway."""

import json
import subprocess
import sys

import anyio
import pytest

pytest.importorskip("mcp")

from calcbasis.mcp_server import create_server  # noqa: E402
from mcp import Client  # noqa: E402


def _call(name, arguments=None):
    async def run():
        async with Client(create_server()) as client:
            result = await client.call_tool(name, arguments or {})
            return result.is_error, json.loads(result.content[0].text)

    return anyio.run(run)


def test_tools_match_the_hosted_service():
    async def run():
        async with Client(create_server()) as client:
            return (await client.list_tools()).tools

    tools = {tool.name: tool for tool in anyio.run(run)}
    assert sorted(tools) == [
        "convert_units",
        "describe_calculation",
        "ping",
        "report_issue",
        "run_calculation",
        "search_calculations",
    ]
    schema = tools["run_calculation"].input_schema
    assert schema["required"] == ["calculation_id", "inputs"]
    assert all(tool.annotations.read_only_hint for tool in tools.values())


def test_search_describe_run_round_trip():
    is_error, found = _call("search_calculations", {"query": "thread stress area"})
    assert not is_error and found["calculations"][0]["id"] == "mechanical/B-01"
    is_error, described = _call("describe_calculation", {"calculation_id": "mechanical/B-01"})
    assert not is_error and described["inputs"][0]["name"] == "nominal_diameter"
    is_error, ran = _call(
        "run_calculation",
        {
            "calculation_id": "mechanical/B-01",
            "inputs": {"nominal_diameter": {"value": 12, "unit": "mm"}},
            "output_units": {"stress_area": "in**2"},
        },
    )
    assert not is_error and ran["results"]["stress_area"]["value"] == pytest.approx(84.2665 / 645.16, rel=1e-5)
    assert ran["result_hash"].startswith("sha256:")


def test_report_issue_returns_a_link_and_sends_nothing():
    is_error, report = _call(
        "report_issue",
        {
            "summary": "Hint for a missing unit is unclear",
            "category": "documentation",
            "calculation_id": "mechanical/B-01",
            "inputs": {"nominal_diameter": "12.3456 mm"},
        },
    )
    assert not is_error and report["submitted"] is False
    assert report["submit_url"].startswith("https://github.com/calcbasis/calcbasis/issues/new?")
    assert report["inputs_attached"] is False and "12.3456" not in report["issue_body"]
    is_error, refused = _call("report_issue", {"summary": "x", "category": "wrong_result"})
    assert is_error and refused["error"]["code"] == "missing_input"


def test_table_inputs_pass_through():
    is_error, ran = _call(
        "run_calculation",
        {
            "calculation_id": "mechanical/W-02",
            "inputs": {"segments": [{"x1": "0 mm", "y1": "0 mm", "x2": "30 mm", "y2": "40 mm"}]},
        },
    )
    assert not is_error and ran["results"]["total_length"]["value"] == pytest.approx(50.0)


def test_engine_errors_are_flagged_as_tool_errors():
    is_error, refused = _call(
        "run_calculation", {"calculation_id": "mechanical/B-01", "inputs": {"nominal_diameter": 12}}
    )
    assert is_error and refused["error"]["code"] == "missing_unit" and "results" not in refused
    for calc_id in ("mechanical/B-09", "b-09"):
        is_error, hosted = _call("run_calculation", {"calculation_id": calc_id, "inputs": {}})
        assert is_error and hosted["error"]["code"] == "hosted_only"
        assert "https://mcp.calcbasis.com/mcp" in hosted["error"]["hint"]
    is_error, converted = _call("convert_units", {"value": 1, "from_unit": "N", "to_unit": "N*m"})
    assert is_error and converted["error"]["code"] == "wrong_dimension"


def test_ping_reports_the_installed_packs():
    is_error, pong = _call("ping")
    assert not is_error and pong["transport"] == "stdio" and "mechanical" in pong["packs"]
    assert pong["calculations"] >= 13


def test_stdio_process_answers_initialize_and_tools_list():
    """Start the real command and speak newline-delimited JSON-RPC to it."""
    process = subprocess.Popen(
        [sys.executable, "-m", "calcbasis.mcp_server"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
    )

    def send(message):
        process.stdin.write(json.dumps(message) + "\n")
        process.stdin.flush()

    def receive(request_id):
        while True:
            line = process.stdout.readline()
            assert line, process.stderr.read()
            message = json.loads(line)
            if message.get("id") == request_id:
                return message

    try:
        send(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2025-06-18",
                    "capabilities": {},
                    "clientInfo": {"name": "pytest", "version": "0"},
                },
            }
        )
        initialized = receive(1)["result"]
        assert initialized["serverInfo"]["name"] == "calcbasis"
        send({"jsonrpc": "2.0", "method": "notifications/initialized"})
        send({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = [tool["name"] for tool in receive(2)["result"]["tools"]]
        assert "run_calculation" in names
        send(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": "convert_units", "arguments": {"value": 1, "from_unit": "m", "to_unit": "mm"}},
            }
        )
        called = receive(3)["result"]
        assert json.loads(called["content"][0]["text"])["result"]["value"] == pytest.approx(1000.0)
        assert not called.get("isError")
    finally:
        process.stdin.close()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
