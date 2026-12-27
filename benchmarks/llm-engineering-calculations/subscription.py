"""Batches for models that are run as Claude Code subagents on a subscription instead of over an API.

Such a subject works inside Claude Code: it also sees Claude Code's own system prompt, and it gets several
tasks in one conversation. Its results are therefore labelled "claude-code-subscription" and are never put in
one ranking with API runs.

    python subscription.py prompt 1/4 model_only              # text to hand to the subagent
    python subscription.py tool LOG search_calculations '{...}'   # the only command a subject may run
    python subscription.py import FILE --model ID --mode MODE --tasks 1/4 --log LOG
"""

from __future__ import annotations

import argparse
import asyncio
import json
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

from prompts import MODES, system_prompt

HERE = Path(__file__).parent
DATA = json.loads((HERE / "tasks.json").read_text())
TOOLS = ["search_calculations", "describe_calculation", "run_calculation", "convert_units"]

BATCH = """You are the subject of a benchmark. Below are {count} independent questions. Treat each one on its own.

{system}

Because there are several questions, write one section for each, in order: a line "### <question label>", then your working in brief, then the JSON block of that question. Your final message must hold all {count} sections; nothing else you write is graded.

{rules}

{questions}"""

NO_TOOLS_RULES = """Rules: do not call any tool at all: no shell, no files, no web, no code, no other agent. One tool call makes the whole batch void."""

TOOL_RULES = """Rules: the CalcBasis tools are reached with this shell command, which is the only command you may run (several may go in one shell call):

{command} <tool> '<JSON arguments>'

{tools}
Do not read any file, do not use the web, do not write code and do not use any other tool. Anything else makes the whole batch void."""


def select(batch: str) -> dict[str, dict]:
    """Batch "2/4" is every fourth task from the second one, under neutral labels.

    The ids would give the refusal tasks away, and so would a batch of nothing but refusals.
    """
    number, _, count = batch.partition("/")
    return {f"Q{i}": t for i, t in enumerate(DATA["tasks"][int(number) - 1 :: int(count)], 1)}


async def _server(name: str = "", arguments: dict | None = None):
    from mcp import Client, StdioServerParameters

    async with Client(StdioServerParameters(command=str(Path(sys.executable).parent / "calcbasis-mcp"))) as client:
        if name:
            result = await client.call_tool(name, arguments or {})
            return "".join(getattr(part, "text", "") for part in result.content)
        tools = [t for t in (await client.list_tools()).tools if t.name in TOOLS]
        lines = [f"{t.name}: {t.description}\nArguments: {json.dumps(t.input_schema)}\n" for t in tools]
        return client.instructions or "", "\n".join(lines)


def prompt(tasks: dict[str, dict], mode: str, log: str) -> str:
    instructions, tools = asyncio.run(_server())
    rules = NO_TOOLS_RULES
    if mode == "model_with_calcbasis":
        command = f"{sys.executable} {Path(__file__).resolve()} tool {log}"
        rules = TOOL_RULES.format(command=command, tools=tools)
    questions = "\n\n".join(f"### {label}\n{t['prompt']}" for label, t in tasks.items())
    return BATCH.format(count=len(tasks), system=system_prompt(mode, instructions), rules=rules, questions=questions)


def call_tool(log: str, name: str, arguments: str) -> str:
    if name not in TOOLS:
        return f"Unknown tool {name}. Tools: {', '.join(TOOLS)}"
    try:
        text = asyncio.run(_server(name, json.loads(arguments)))
    except Exception as error:  # the model sees its own mistake
        text = json.dumps({"status": "error", "error": str(error)[:500]})
    with Path(log).open("a") as file:
        file.write(json.dumps({"name": name, "arguments": arguments, "result": text}, ensure_ascii=False) + "\n")
    return text


def sections(text: str, tasks: dict[str, dict]) -> dict[str, str]:
    """Split a batch reply at its "### <label>" lines; the result is keyed by task id."""
    found, current = dict.fromkeys(tasks, ""), None
    for line in text.splitlines(keepends=True):
        heading = line.strip().strip("#*: ").split(" ")[0].rstrip(":.") if line.startswith("#") else None
        if heading in found:
            current = heading
        elif current:
            found[current] += line
    return {tasks[label]["id"]: part for label, part in found.items()}


def import_batch(args) -> Path:
    tasks = select(args.tasks)
    path = HERE / "runs" / f"{args.model}.subscription.jsonl"
    path.parent.mkdir(exist_ok=True)
    rows = [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []
    done = {(r["task"], r["mode"], r["attempt"]) for r in rows if r["benchmark_version"] == DATA["version"]}
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=HERE, text=True).strip()
    log = Path(args.log) if args.log else None
    calls = [json.loads(line) for line in log.read_text().splitlines()] if log and log.exists() else []
    with path.open("a") as file:
        for task_id, reply in sections(Path(args.file).read_text(), tasks).items():
            if (task_id, args.mode, args.attempt) in done:
                sys.exit(f"{task_id} {args.mode} #{args.attempt} is already in {path.name}")
            row = {
                "task": task_id,
                "mode": args.mode,
                "attempt": args.attempt,
                "model": args.model,
                "access": "claude-code-subscription",
                "date": datetime.now(UTC).isoformat(timespec="seconds"),
                "benchmark_version": DATA["version"],
                "engine_commit": commit,
                "temperature": None,
                "batch": args.tasks,
                "batch_tool_calls": len(calls),
                "reply": reply.strip(),
            }
            file.write(json.dumps(row, ensure_ascii=False) + "\n")
    if calls:
        kept = (
            HERE / "runs" / "tool-calls" / f"{args.model}.batch-{args.tasks.replace('/', '-of-')}.{args.attempt}.jsonl"
        )
        kept.parent.mkdir(exist_ok=True)
        kept.write_text(log.read_text())
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prompt")
    p.add_argument("tasks")
    p.add_argument("mode", choices=list(MODES))
    p.add_argument("--log", default="tool-calls.jsonl")
    p = sub.add_parser("tool")
    p.add_argument("log")
    p.add_argument("name")
    p.add_argument("arguments", nargs="?", default="{}")
    p = sub.add_parser("import")
    p.add_argument("file")
    p.add_argument("--model", required=True)
    p.add_argument("--mode", required=True, choices=list(MODES))
    p.add_argument("--tasks", required=True)
    p.add_argument("--attempt", type=int, default=1)
    p.add_argument("--log")
    args = parser.parse_args()
    if args.command == "prompt":
        print(prompt(select(args.tasks), args.mode, args.log))
    elif args.command == "tool":
        print(call_tool(args.log, args.name, args.arguments))
    else:
        print(import_batch(args))


if __name__ == "__main__":
    main()
