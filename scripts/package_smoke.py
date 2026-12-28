"""Use the installed packages the way a user would. Run it with the Python they are installed in.

    uv venv /tmp/clean && uv pip install --python /tmp/clean "dist/<core wheel>[mcp,validation]" dist/<pack wheel>
    /tmp/clean/bin/python scripts/package_smoke.py

It starts the installed ``calcbasis-mcp`` command, talks MCP to it, and runs all verification cases of the
repository against the installed packages.
"""

from __future__ import annotations

import asyncio
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import calcbasis
import calcbasis_mechanical
from calcbasis import validation
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parent.parent
CASES = validation.load_cases(ROOT / "validation")


def check(ok: bool, what: str, detail: object = None) -> None:
    print(("ok    " if ok else "FAIL  ") + what)
    if not ok:
        raise SystemExit(f"{what}: {detail}")


async def talk_mcp() -> None:
    command = StdioServerParameters(command=str(Path(sys.executable).parent / "calcbasis-mcp"))
    async with stdio_client(command) as (read, write), ClientSession(read, write) as session:

        async def call(tool: str, **arguments: object) -> dict:
            return json.loads((await session.call_tool(tool, arguments)).content[0].text)

        started = await session.initialize()
        check(started.server_info.version == calcbasis.__version__, f"calcbasis-mcp {calcbasis.__version__} starts")
        pong = await call("ping")
        check(pong["packs"] == ["mechanical"] and pong["calculations"] > 5000, "the pack is found", pong)
        for query in ("bolt torque nut factor", "螺栓拧多大扭矩"):
            found = await call("search_calculations", query=query)
            check("mechanical/B-02-short" in [c["id"] for c in found["calculations"]], f"search: {query}", found)
        inputs = {"nominal_diameter": "12 mm", "nut_factor": 0.2, "preload": "40 kN"}
        done = await call("run_calculation", calculation_id="mechanical/B-02-short", inputs=inputs)
        torque = done["results"]["torque"]
        check(torque["unit"] == "N*m" and abs(torque["value"] - 96) < 1e-9, "0.2 · 12 mm · 40 kN = 96 N·m", torque)
        inputs["nominal_diameter"] = 12
        refused = await call("run_calculation", calculation_id="mechanical/B-02-short", inputs=inputs)
        check(refused["error"]["code"] == "missing_unit", "an input without a unit is refused", refused)
        hosted = await call("run_calculation", calculation_id="mechanical/B-09", inputs={})
        check(hosted["error"]["code"] == "hosted_only", "a closed-source calculation is not in the package", hosted)


def run_case(number: int) -> str | None:
    result = validation.run_case(CASES[number])
    return None if result.passed else CASES[number].id


def main() -> None:
    for module in (calcbasis, calcbasis_mechanical):
        check(not Path(module.__file__).is_relative_to(ROOT / "packages"), f"{module.__name__} is the installed one")
    asyncio.run(talk_mcp())
    with Pool() as pool:
        failed = [case for case in pool.map(run_case, range(len(CASES)), chunksize=200) if case]
    check(not failed and len(CASES) > 30_000, f"{len(CASES)} verification cases pass", failed[:10])


if __name__ == "__main__":
    main()
