"""Local MCP server over stdio, for self-hosting (PRD section 8.2).

Exposes the same tools as the hosted service, backed directly by the engine in this
process. Requires the optional dependency: ``pip install "calcbasis[mcp]"`` plus at least one
domain pack such as ``calcbasis-mechanical``. Start it with ``calcbasis-mcp``.

Nothing leaves the machine: there is no network access, account, metering or telemetry.
``report_issue`` only writes the report and returns a link; the user decides whether to submit it.
"""

# No "from __future__ import annotations" here: the MCP SDK reads the tool signatures at run time,
# and the annotation types are imported inside create_server().
import json
import sys
from importlib import metadata
from typing import Annotated, Any

from . import api, issue_report
from ._version import DISCLAIMER, ENGINE_VERSION

INSTRUCTIONS = (
    "CalcBasis runs auditable engineering calculations. Workflow: search_calculations, then "
    "describe_calculation, then run_calculation. Every dimensioned input must carry a unit. "
    "Requests outside a calculation's applicability limits are refused without a number. "
    "Always pass warnings on to the user. When a result has an edition_notice (or a search result has old_edition), "
    "tell the user first that it follows an old edition of the standard and is for reference only. " + DISCLAIMER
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
            "Find engineering calculations by keywords, a plain question, a standard or an id, in English or "
            "Chinese, for example 'bolt preload torque', 'how much torque for an M16 bolt', 'ASME B31.3 wall "
            "thickness' or '螺栓拧多大扭矩'. Name the thing and what you want to know about it; values such as "
            "'200 Nm' or '40 bar' are ignored, so leave them for run_calculation. Typos and common synonyms (water "
            "hammer = surge) are handled. Returns the 5 best matches by default, best first, each with a summary "
            "of what it computes and why it matched: read the summaries and pick the one that fits, the first is "
            "not always it. standards_not_found lists standards in the query that no calculation covers. Narrow "
            "with group or standard, or read on with offset = next_offset. Always start here, then call "
            "describe_calculation before run_calculation. An empty query lists everything."
        ),
        annotations=read_only,
    )
    def search_calculations(
        query: Annotated[
            str, Field(description="Keywords or a short question describing the engineering problem.")
        ] = "",
        limit: Annotated[int, Field(description="Maximum number of results.", ge=1, le=50)] = 5,
        group: Annotated[
            str | None,
            Field(
                description="Only this group, for example 'bolted-joints', 'welds', 'pressure-design', "
                "'liquid-flow' (see matches_by_group)."
            ),
        ] = None,
        standard: Annotated[
            str | None,
            Field(description="Only calculations based on this standard, for example 'ASME B31.3', 'VDI 2230'."),
        ] = None,
        offset: Annotated[
            int,
            Field(description="Skip this many results: pass next_offset of the previous page to read on.", ge=0),
        ] = 0,
    ) -> CallToolResult:
        return result(api.search_calculations(query, limit=limit, group=group, standard=standard, offset=offset))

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
            'inputs, and a thread size such as "M12" where also_accepts says so. '
            "Inputs outside the applicability range are refused with status 'error' and a hint that says "
            "what to change; no number is returned in that case. Always pass warnings on to the user, and first of "
            "all the edition_notice if there is one: the calculation then follows an old edition of a standard. "
            + DISCLAIMER
        ),
        annotations=read_only,
    )
    def run_calculation(
        calculation_id: Annotated[
            str, Field(description="Id from search_calculations, for example 'mechanical/B-02-short'.")
        ],
        inputs: Annotated[
            dict[str, Any],
            Field(
                description='Input values by name, for example {"nominal_diameter": {"value": 12, "unit": "mm"}, '
                '"nut_factor": 0.2, "preload": {"value": 40, "unit": "kN"}} for mechanical/B-02-short.'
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
        description=(
            "Prepare a problem report for the CalcBasis maintainers: a result that disagrees with a trusted "
            "reference, a wrong formula or source, a case that was wrongly accepted or refused, a unit problem, "
            "unclear documentation, or a calculation that is missing. This local server sends nothing: it returns "
            "submit_url, a link that opens the pre-filled PUBLIC GitHub issue for the user to submit. Leave out "
            "names, companies and anything confidential. The inputs of the calculation are NOT included unless "
            "the user has agreed to publish them (user_consented_to_share_inputs = true)."
        ),
        annotations=read_only,
    )
    def report_issue(
        summary: Annotated[str, Field(description="One line that says what is wrong (at most 120 characters).")],
        category: Annotated[
            str,
            Field(
                description="One of: " + ", ".join(issue_report.CATEGORIES) + ". 'wrong_result' also needs "
                "expected_value and expected_basis."
            ),
        ],
        calculation_id: Annotated[
            str | None,
            Field(description="Calculation the report is about. Omit only for a missing calculation or a remark."),
        ] = None,
        calculation_version: Annotated[
            str | None, Field(description="Version from the result. Omit for the latest.")
        ] = None,
        result_hash: Annotated[
            str | None, Field(description="result_hash of the result in question, copied unchanged.")
        ] = None,
        details: Annotated[
            str | None, Field(description="What happened and why it is wrong (at most 4000 characters).")
        ] = None,
        reported_value: Annotated[str | None, Field(description="Value CalcBasis returned, with unit.")] = None,
        expected_value: Annotated[str | None, Field(description="Value you expected, with unit.")] = None,
        expected_basis: Annotated[
            str | None,
            Field(description="Where the expected value comes from: standard and clause, textbook, hand calculation."),
        ] = None,
        inputs: Annotated[
            dict[str, Any] | None,
            Field(description="Inputs that reproduce the problem. Included only with the user's agreement."),
        ] = None,
        user_consented_to_share_inputs: Annotated[
            bool, Field(description="True only if the user explicitly agreed to publish the inputs.")
        ] = False,
    ) -> CallToolResult:
        prepared = api.prepare_issue_report(
            summary,
            category=category,
            calculation_id=calculation_id,
            calculation_version=calculation_version,
            result_hash=result_hash,
            details=details,
            reported_value=reported_value,
            expected_value=expected_value,
            expected_basis=expected_basis,
            inputs=inputs,
            user_consented_to_share_inputs=user_consented_to_share_inputs,
            channel="self-hosted",
        )
        if prepared.get("status") != "ok":
            return result(prepared)
        return result(
            {
                "status": "ok",
                "submitted": False,
                "reason": "A self-hosted server sends nothing.",
                "submit_url": prepared["submit_url"],
                "next_step": "Give submit_url to the user: opening it shows the pre-filled issue, and they press "
                "Submit."
                if prepared["submit_url_includes_body"]
                else "Give submit_url to the user and ask them to paste issue_body into the form before pressing "
                "Submit.",
                "issue_title": prepared["title"],
                "issue_body": prepared["body"],
                "inputs_attached": prepared["inputs_attached"],
            }
        )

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
