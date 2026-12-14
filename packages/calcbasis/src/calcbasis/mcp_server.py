"""Local MCP server over stdio, for self-hosting (PRD section 8.2).

Exposes the same five tools as the hosted service, backed directly by the engine in this
process. Requires the optional dependency: ``pip install "calcbasis[mcp]"`` plus at least one
domain pack such as ``calcbasis-mechanical``. Start it with ``calcbasis-mcp``.

Nothing leaves the machine: there is no network access, account, metering or telemetry.
"""

# No "from __future__ import annotations" here: the MCP SDK reads the tool signatures at run time,
# and the annotation types are imported inside create_server().
import json
import sys
from importlib import metadata
from typing import Annotated, Any

from . import api
from ._version import DISCLAIMER, ENGINE_VERSION

INSTRUCTIONS = (
    "CalcBasis runs auditable engineering calculations. Workflow: search_calculations, then "
    "describe_calculation, then run_calculation. Every dimensioned input must carry a unit. "
    "Requests outside a calculation's applicability limits are refused without a number. "
    "Always pass warnings on to the user. " + DISCLAIMER
)


def load_packs() -> list[str]:
    """Import every installed domain pack (entry-point group ``calcbasis.packs``)."""
    loaded = []
    for entry_point in sorted(metadata.entry_points(group="calcbasis.packs"), key=lambda ep: ep.name):
        entry_point.load()
        loaded.append(entry_point.name)
    return loaded


def create_server():
    """Build the MCP server. Imported lazily so the engine itself never needs the MCP SDK."""
    try:
        from mcp.server import MCPServer
        from mcp.types import CallToolResult, TextContent, ToolAnnotations
        from pydantic import Field
    except ImportError as error:  # pragma: no cover - exercised only without the extra
        raise SystemExit(
            'The local MCP server needs the MCP SDK. Install it with: pip install "calcbasis[mcp]"'
        ) from error

    packs = load_packs()
    server = MCPServer("calcbasis", version=ENGINE_VERSION, instructions=INSTRUCTIONS)
    read_only = ToolAnnotations(
        read_only_hint=True, destructive_hint=False, idempotent_hint=True, open_world_hint=False
    )

    def result(payload: dict[str, Any]) -> CallToolResult:
        # Same wire format as the hosted gateway: the engine result as JSON text, flagged on error.
        return CallToolResult(
            content=[TextContent(type="text", text=json.dumps(payload, ensure_ascii=False))],
            is_error=payload.get("status") != "ok",
        )

    @server.tool(
        description=(
            "Find engineering calculations by keyword (English or Chinese), for example 'bolt preload torque' or "
            "'螺纹 应力截面积'. Returns ids, names and a summary of what each calculation covers and does not cover. "
            "Always start here, then call describe_calculation before run_calculation. An empty query lists "
            "everything. Each result has a tier (open, cloud, enterprise) and an availability: 'available' can be "
            "run now, 'planned' is listed for information only and cannot be run yet."
        ),
        annotations=read_only,
    )
    def search_calculations(
        query: Annotated[str, Field(description="Keywords describing the engineering problem.")] = "",
        limit: Annotated[int, Field(description="Maximum number of results.", ge=1, le=50)] = 10,
    ) -> CallToolResult:
        return result(api.search_calculations(query, limit=limit))

    @server.tool(
        description=(
            "Get the full contract of one calculation before running it: every input with its unit, allowed range "
            "and default (with the reason for the default), outputs, formulas, assumptions, applicability limits "
            "and method sources. Read the limitations: if the case is outside them, do not use this calculation."
        ),
        annotations=read_only,
    )
    def describe_calculation(
        calculation_id: Annotated[
            str, Field(description="Id from search_calculations, for example 'mechanical/B-01'.")
        ],
        version: Annotated[
            str | None, Field(description="Calculation version to describe. Omit for the latest.")
        ] = None,
    ) -> CallToolResult:
        return result(api.describe_calculation(calculation_id, version))

    @server.tool(
        description=(
            "Run a calculation and get an auditable result: values with units, intermediate values, formulas, "
            "defaults used, warnings, method sources, version and a result_hash. Every dimensioned input MUST carry "
            'a unit, as {"value": 12, "unit": "mm"} or "12 mm"; bare numbers are only accepted for dimensionless '
            "inputs. Inputs outside the applicability range are refused with status 'error' and a hint that says "
            "what to change; no number is returned in that case. Always pass warnings on to the user. " + DISCLAIMER
        ),
        annotations=read_only,
    )
    def run_calculation(
        calculation_id: Annotated[
            str, Field(description="Id from search_calculations, for example 'mechanical/B-02-long'.")
        ],
        inputs: Annotated[
            dict[str, Any],
            Field(
                description='Input values by name, for example {"nominal_diameter": {"value": 12, "unit": "mm"}, '
                '"nut_factor": 0.2}.'
            ),
        ],
        output_units: Annotated[
            dict[str, str] | None,
            Field(description='Optional units for outputs, for example {"preload": "kN", "torque": "lbf*ft"}.'),
        ] = None,
        calculation_version: Annotated[
            str | None, Field(description="Pin a calculation version for reproducibility. Omit for the latest.")
        ] = None,
    ) -> CallToolResult:
        return result(
            api.run_calculation(
                calculation_id, inputs, output_units=output_units, calculation_version=calculation_version
            )
        )

    @server.tool(
        description=(
            "Convert a value between two units with a dimension check, for example 50 lbf*ft to N*m or 640 MPa to "
            "psi. Incompatible units (for example N to N*m) are refused."
        ),
        annotations=read_only,
    )
    def convert_units(
        value: Annotated[float, Field(description="The number to convert.")],
        from_unit: Annotated[str, Field(description="Unit of the value, for example 'lbf*ft'.")],
        to_unit: Annotated[str, Field(description="Unit to convert to, for example 'N*m'.")],
    ) -> CallToolResult:
        return result(api.convert_units(value, from_unit, to_unit))

    @server.tool(
        description="Check that the local CalcBasis engine is loaded. Returns versions and the installed domain packs.",
        annotations=read_only,
    )
    def ping() -> CallToolResult:
        return result({**api.ping(), "transport": "stdio", "packs": packs})

    return server


def main() -> None:
    if len(sys.argv) > 1:
        print(
            "calcbasis-mcp: local CalcBasis MCP server over stdio.\n"
            "It takes no arguments; configure your MCP client to run this command.\n"
            f"Engine {ENGINE_VERSION}. Installed domain packs: {', '.join(load_packs()) or 'none'}.",
            file=sys.stderr,
        )
        raise SystemExit(0 if sys.argv[1] in ("-h", "--help", "--version") else 2)
    create_server().run()


if __name__ == "__main__":
    main()
