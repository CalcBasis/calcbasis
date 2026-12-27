"""Run models over OpenRouter, in both modes, and keep every raw reply.

    export OPENROUTER_API_KEY=...            # never pass a key on the command line
    uv run python run.py --model <id> --tasks N01,N05,N10,X03,X07 --attempts 1 --max-cost 1
    uv run python run.py --model <id> --attempts 3 --max-cost 5

The CalcBasis tools run on this machine (calcbasis-mcp over stdio), at the version checked out here:
nothing goes to mcp.calcbasis.com, so a run uses no public quota and does not enter its statistics.
Finished attempts are skipped, so an interrupted run can be started again.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from prompts import MODES, system_prompt
from score import read_rows

HERE = Path(__file__).parent
API = "https://openrouter.ai/api/v1/chat/completions"
TOOLS = ["search_calculations", "describe_calculation", "run_calculation", "convert_units"]
MAX_TOOL_ROUNDS = 15


def _post(body: dict[str, Any], key: str) -> dict[str, Any]:
    request = urllib.request.Request(
        API,
        data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    for wait in (5, 15, 45, None):
        try:
            with urllib.request.urlopen(request, timeout=600) as response:
                reply = json.load(response)
            if "choices" in reply:
                return reply
            problem = str(reply.get("error"))
        except urllib.error.HTTPError as error:
            problem = f"HTTP {error.code}: {error.read().decode(errors='replace')[:500]}"
            if error.code not in (408, 429, 500, 502, 503, 504):
                raise SystemExit(problem) from error
        except (urllib.error.URLError, TimeoutError) as error:
            problem = str(error)
        if wait is None:
            raise RuntimeError(problem)
        time.sleep(wait)
    raise AssertionError("unreachable")


async def attempt(args, key: str, task: dict[str, Any], mode: str, client, tools, instructions) -> dict[str, Any]:
    messages: list[dict[str, Any]] = [
        {"role": "system", "content": system_prompt(mode, instructions)},
        {"role": "user", "content": task["prompt"]},
    ]
    row: dict[str, Any] = {"tool_calls": [], "input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0}
    started = time.monotonic()
    for step in range(MAX_TOOL_ROUNDS + 1):
        body: dict[str, Any] = {"model": args.model, "messages": messages, "max_tokens": args.max_tokens}
        body["usage"] = {"include": True}
        if args.temperature is not None:
            body["temperature"] = args.temperature
        if mode == "model_with_calcbasis":
            body["tools"] = tools
            if step == MAX_TOOL_ROUNDS:
                body["tool_choice"] = "none"
        reply = await asyncio.to_thread(_post, body, key)
        usage = reply.get("usage") or {}
        row["input_tokens"] += usage.get("prompt_tokens", 0)
        row["output_tokens"] += usage.get("completion_tokens", 0)
        row["cost_usd"] += usage.get("cost") or 0.0
        row["model_reported"], row["provider"] = reply.get("model"), reply.get("provider")
        choice = reply["choices"][0]
        message = choice["message"]
        calls = message.get("tool_calls") or []
        if not calls or mode == "model_only":
            row.update(reply=message.get("content") or "", finish_reason=choice.get("finish_reason"))
            break
        messages.append(message)
        for call in calls:
            name, raw = call["function"]["name"], call["function"].get("arguments") or "{}"
            try:
                if name not in TOOLS:
                    raise ValueError(f"unknown tool {name}")
                result = await client.call_tool(name, json.loads(raw))
                text = "".join(getattr(part, "text", "") for part in result.content)
            except Exception as error:  # the model sees its own mistake, as in any MCP client
                text = json.dumps({"status": "error", "error": str(error)[:500]})
            row["tool_calls"].append({"name": name, "arguments": raw, "result": text})
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": text})
    row["seconds"] = round(time.monotonic() - started, 1)
    return row


async def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", required=True, help="OpenRouter model id")
    parser.add_argument("--modes", default=",".join(MODES))
    parser.add_argument("--tasks", default="", help="comma-separated ids; default: all")
    parser.add_argument("--attempts", type=int, default=1)
    parser.add_argument("--temperature", type=float, help="default: the provider's own default")
    parser.add_argument("--max-tokens", type=int, default=16000)
    parser.add_argument("--max-cost", type=float, required=True, help="stop when this run has cost this many USD")
    parser.add_argument("--out", type=Path, default=HERE / "runs")
    args = parser.parse_args()

    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        sys.exit("Set OPENROUTER_API_KEY in the environment.")
    data = json.loads((HERE / "tasks.json").read_text())
    wanted = {t for t in args.tasks.split(",") if t}
    unknown = wanted - {t["id"] for t in data["tasks"]}
    if unknown or set(args.modes.split(",")) - set(MODES):
        sys.exit(f"Unknown task or mode: {sorted(unknown) or args.modes}")
    tasks = [t for t in data["tasks"] if not wanted or t["id"] in wanted]
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=HERE, text=True).strip()

    args.out.mkdir(exist_ok=True)
    path = args.out / f"{args.model.replace('/', '__').replace(':', '_')}.jsonl"
    kept = path.with_suffix(".jsonl.gz")  # finished runs are stored compressed
    rows = [r for p in (path, kept) if p.exists() for r in read_rows(p)]
    done = {(r["task"], r["mode"], r["attempt"]) for r in rows if r["benchmark_version"] == data["version"]}

    from mcp import Client, StdioServerParameters

    spent = 0.0
    async with Client(StdioServerParameters(command=str(Path(sys.executable).parent / "calcbasis-mcp"))) as client:
        listed = await client.list_tools()
        tools = [
            {
                "type": "function",
                "function": {"name": t.name, "description": t.description, "parameters": t.input_schema},
            }
            for t in listed.tools
            if t.name in TOOLS
        ]
        for number in range(1, args.attempts + 1):
            for task in tasks:
                for mode in args.modes.split(","):
                    if (task["id"], mode, number) in done:
                        continue
                    if spent >= args.max_cost:
                        sys.exit(f"Stopped at the cost limit: {spent:.2f} USD spent.")
                    row = await attempt(args, key, task, mode, client, tools, client.instructions or "")
                    spent += row["cost_usd"]
                    row = {
                        "task": task["id"],
                        "mode": mode,
                        "attempt": number,
                        "model": args.model,
                        "access": "openrouter",
                        "date": datetime.now(UTC).isoformat(timespec="seconds"),
                        "benchmark_version": data["version"],
                        "engine_commit": commit,
                        "temperature": args.temperature,
                    } | row
                    with path.open("a") as file:
                        file.write(json.dumps(row, ensure_ascii=False) + "\n")
                    print(f"{task['id']} {mode} #{number}: {row['cost_usd']:.4f} USD, total {spent:.3f}", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
