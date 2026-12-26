"""mechanical/Y-1404 — tool cost per piece."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import KSU, TOOL_COST

CALC_ID = "mechanical/Y-1404"


def _formula(v, ctx):
    pieces = v["tool_life"] / v["cutting_time"]
    full = math.floor(pieces * (1.0 + 1e-9))
    if full < 1:
        ctx.warn("edge_change_in_cut", "The edge does not last for one piece; it must be changed during the cut.")
    used = float(full) if full >= 1 else pieces
    edge = (v["tool_price"] + (v["edges"] - 1.0) * v["regrind_cost"]) / v["edges"] + v["holder_price"] / v[
        "holder_edges"
    ]
    change = v["hourly_rate"] / 60.0 * v["change_time"] / used
    return {
        "edge_cost": edge,
        "pieces_per_edge": pieces,
        "full_pieces_per_edge": full,
        "tool_cost": edge / used,
        "change_cost": change,
        "total_cost": edge / used + change,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Tool cost per piece",
        version="1.0.0",
        summary="Cost of a cutting edge of an indexable, reground or solid tool with its holder, the number of pieces per edge, and the tool cost per piece with the time for changing the edge.",
        keywords=(
            "tool cost per piece",
            "cost per cutting edge",
            "insert cost",
            "regrinding cost",
            "pieces per edge",
            "单件刀具费用",
            "刀片成本",
            "重磨费用",
            "每刃加工件数",
        ),
        inputs=(
            Param("tool_price", "Price of the insert or of the tool, in any currency.", symbol="P_t", hard_min=0.0),
            Param(
                "edges",
                "Cutting edges per insert; for a tool that is reground, the number of regrinds plus 1.",
                symbol="n_e",
                hard_min=1.0,
                whole=True,
                hard_max=10000.0,
            ),
            Param(
                "regrind_cost",
                "Cost of one regrind.",
                symbol="C_g",
                required=False,
                default=0.0,
                default_reason="not reground",
                hard_min=0.0,
            ),
            Param(
                "holder_price",
                "Price of the holder.",
                symbol="P_h",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "holder_edges",
                "Edges used up over the life of the holder.",
                symbol="n_h",
                required=False,
                default=1.0,
                default_reason="only matters with a holder price",
                hard_min=1.0,
                whole=True,
            ),
            Param("tool_life", "Tool life per edge.", unit="min", symbol="T", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "cutting_time",
                "Cutting time per piece.",
                unit="min",
                symbol="t_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "change_time",
                "Time to change or index the edge.",
                unit="min",
                symbol="t_ch",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "hourly_rate",
                "Cost of machine and operator per hour.",
                symbol="R",
                required=False,
                default=0.0,
                default_reason="time for the change not counted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("edge_cost", "Cost of one cutting edge.", "1", "C_e"),
            Output("pieces_per_edge", "Pieces per edge, not rounded.", "1", "N"),
            Output("full_pieces_per_edge", "Whole pieces per edge, if the edge is changed between pieces.", "1", "N_f"),
            Output("tool_cost", "Tool cost per piece.", "1", "K_t"),
            Output("change_cost", "Cost of the time for changing, per piece.", "1", "K_ch"),
            Output("total_cost", "Both together.", "1", "K"),
        ),
        formulas=(
            "C_e = [P_t + (n_e − 1)·C_g]/n_e + P_h/n_h",
            "N = T/t_c, N_f = ⌊N⌋",
            "K_t = C_e/N_u, K_ch = R·t_ch/(60·N_u), N_u = N_f or N if N < 1",
        ),
        assumptions=(
            "The edge is changed between two pieces, so only whole pieces count, unless one piece takes more than one edge.",
            "For inserts leave regrind_cost at zero.",
        ),
        limitations=("Broken edges and unused edges are not included; lower the number of edges to allow for them.",),
        sources=(
            TOOL_COST,
            KSU,
        ),
        related=(
            "mechanical/Y-1401",
            "mechanical/Y-1304",
            "mechanical/Y-2002",
        ),
        formula=_formula,
    )
)
