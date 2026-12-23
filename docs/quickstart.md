# Quick start: try CalcBasis from an AI assistant

CalcBasis is used through MCP tools by an AI agent, not through a web page. This guide connects an assistant to
the hosted server, which is a free public beta: it has no uptime promise, and its limits may change. Every
result states its sources and assumptions; check them before relying on a number for a real design
decision, and if one looks wrong, report it with the `report_issue` tool.

Endpoint (MCP over Streamable HTTP, no sign-in):

```
https://mcp.calcbasis.com/mcp
```

The server speaks MCP revision 2026-07-28 (no handshake, no sessions) and still answers clients on the
2025 revisions.

There is no sign-in. Each network address has a daily allowance (the `ping` tool states it); a call past it
is refused with `rate_limited` and the time the allowance resets. Inputs and results are not stored; calls
are counted per tool and calculation, without addresses ([details](operations.md#what-is-recorded)).

## Connect

**Claude Code** (run in a terminal, not inside a session):

```bash
claude mcp add --transport http calcbasis https://mcp.calcbasis.com/mcp
```

**Claude (claude.ai or the desktop app):** open Settings, then Connectors, choose to add a custom connector and
enter the endpoint above. No authentication is needed.

**Any other MCP client:** add a remote server of type Streamable HTTP with the endpoint above.

**Run it yourself instead:** see "Run it locally (stdio)" in the [README](../README.md) for the local
stdio server, which needs no network access.

## The tools

| Tool | What it is for |
| --- | --- |
| `search_calculations` | Find calculations by keyword, in English or Chinese. |
| `describe_calculation` | Inputs with units and limits, outputs, formulas, assumptions, limitations and sources. |
| `run_calculation` | Run one calculation. Returns results, warnings, the sources and a `result_hash`. |
| `convert_units` | Convert a value between compatible units. |
| `report_issue` | Report a problem to the maintainers. See [reporting-problems.md](reporting-problems.md). |
| `ping` | Check that the engine answers, and which catalog it serves. |

## Prompts to try

- "Using CalcBasis, what tightening torque gives 38 kN preload in an M12 bolt with thread and head friction
  0.12? The head bearing diameter is 16.6 mm and the hole is 13.5 mm."
- "With CalcBasis, check an M12 class 8.8 bolt preloaded to 38 kN under an 8 kN external tensile load. Assume
  the bolt takes 20 % of the external load."
- "Use CalcBasis to size a fillet weld for a C-shaped weld group (150 mm vertical run, two 100 mm horizontal
  runs) carrying 60 kN at 250 mm eccentricity, allowable weld stress 140 MPa."
- "Ask CalcBasis for the stress area of a 12 bolt." The diameter has no unit, so the engine refuses and tells
  the assistant what to send instead of guessing.

Things worth watching for in the answers:

- Dimensioned inputs without a unit are refused, not guessed.
- Inputs outside the range a method is valid for return `out_of_scope` with a reason and no number.
- Assumptions the engine made, and anything unusual about the inputs, come back as warnings.
- A calculation that follows an old edition of a standard says so: `edition_notice` in the description and in every
  result, `old_edition` in search results. Use it for reference only, and the edition in force for design.
- Every result names the method's sources and the calculation version.

Step-by-step versions of two such sessions, with the exact inputs and results, are in
[Worked examples](examples.md). The full list of calculations is in the [capability catalog](../CATALOG.md).
