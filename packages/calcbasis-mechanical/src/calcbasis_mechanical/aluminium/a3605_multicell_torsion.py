"""mechanical/A-3605 — torsion of hollow extrusions with several cells (mechanics)."""

from __future__ import annotations

from math import degrees

from calcbasis import Calculation, Output, Param, Source, register

from ._en1999 import bad, load, passes, positive

CALC_ID = "mechanical/A-3605"


def _formula(v, ctx):
    cells = v["cells"]
    count = len(cells)
    outer = [row["outer_length"] / row["outer_thickness"] for row in cells]
    shared = []
    for row in cells[:-1]:
        if row["web_length"] <= 0.0 or row["web_thickness"] <= 0.0:
            raise bad("A cell before the last one has no wall to the next cell.", "Enter web_length and web_thickness.")
        shared.append(row["web_length"] / row["web_thickness"])
    if cells[-1]["web_length"] > 0.0:
        raise bad("The last cell has no next cell.", "Set its web_length to 0, and count its end wall as outer wall.")
    # q_i*(sum of s/t) - q_(i-1)*s/t - q_(i+1)*s/t = 2*A_i for G*twist = 1, a chain of equations
    left = [0.0] + shared
    right = shared + [0.0]
    ratio, flow = [], []
    for i in range(count):
        pivot = outer[i] + left[i] + right[i] - (left[i] * ratio[i - 1] if i else 0.0)
        ratio.append(right[i] / pivot)
        flow.append((2.0 * cells[i]["area"] + (left[i] * flow[i - 1] if i else 0.0)) / pivot)
    for i in range(count - 2, -1, -1):
        flow[i] += ratio[i] * flow[i + 1]
    constant = 2.0 * sum(row["area"] * q for row, q in zip(cells, flow, strict=True))
    scale = v["torque"] * 1.0e6 / constant
    walls = [q * scale / row["outer_thickness"] for row, q in zip(cells, flow, strict=True)]
    webs = [abs(flow[i] - flow[i + 1]) * scale / cells[i]["web_thickness"] for i in range(count - 1)]
    largest = max(walls + webs)
    out = {
        "torsion_constant": constant,
        "largest_stress": largest,
        "outer_stress": max(walls),
        "web_stress": max(webs, default=0.0),
        "largest_flow": max(flow) * scale,
        "twist": degrees(scale / v["shear_modulus"]) * 1.0e3,
    }
    if v["shear_strength"] is not None:
        out["utilization"] = largest / v["shear_strength"]
        passes(ctx, out["utilization"], "The thinnest wall")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Torsion of a multi-cell aluminium extrusion",
        version="1.0.0",
        summary=(
            "Shear stresses, torsion constant and twist of a hollow aluminium extrusion with one or more "
            "cells in a row."
        ),
        keywords=(
            "multi-cell hollow extrusion torsion",
            "torsion constant two cell box aluminium",
            "shear flow multicell Bredt aluminum profile",
            "铝合金 多腔型材 扭转",
            "多室闭口截面 抗扭惯性矩 剪力流",
        ),
        inputs=(
            load("torque", "Torque on the section.", "kN*m", "T"),
            Param(
                "cells",
                "Cells in order along the row.",
                kind="table",
                symbol="i",
                max_rows=20,
                fields=(
                    positive("area", "Area inside the middle line of the walls of the cell.", "mm**2", "A_i"),
                    positive(
                        "outer_length", "Length of the outer walls of the cell, along the middle line.", "mm", "s_i"
                    ),
                    positive("outer_thickness", "Thickness of these walls.", "mm", "t_i"),
                    load("web_length", "Length of the wall to the next cell; 0 for the last cell.", "mm", "s_w"),
                    load("web_thickness", "Thickness of the wall to the next cell; 0 for the last cell.", "mm", "t_w"),
                ),
            ),
            positive(
                "shear_strength", "Design shear strength, with softening near welds.", "MPa", "f_v", required=False
            ),
            positive(
                "shear_modulus",
                "Shear modulus.",
                "MPa",
                "G",
                default=27000.0,
                default_reason="Value of GB 50429 and EN 1999-1-1.",
            ),
        ),
        outputs=(
            Output("torsion_constant", "Torsion constant.", "mm**4", "I_t"),
            Output("largest_stress", "Largest shear stress.", "MPa", "τ_max"),
            Output("outer_stress", "Largest shear stress in an outer wall.", "MPa", "τ_o"),
            Output("web_stress", "Largest shear stress in a wall between cells.", "MPa", "τ_w"),
            Output("largest_flow", "Largest shear flow of a cell.", "N/mm", "q_max"),
            Output("twist", "Twist per metre.", "deg/m", "θ"),
            Output("utilization", "Largest utilization; at most 1.", "1", "U"),
        ),
        formulas=(
            "q_i·(s_i/t_i + Σ s_w/t_w) − q_i−1·(s_w/t_w)_i−1 − q_i+1·(s_w/t_w)_i = 2·A_i·G·θ",
            "T = 2·Σ(A_i·q_i), I_t = T/(G·θ)",
            "τ_i = q_i/t_i, τ_w = |q_i − q_i+1|/t_w",
            "q_max = max(q_i), τ_o = max(τ_i)",
            "τ_max = max(τ_o, τ_w), U = τ_max/f_v",
        ),
        assumptions=(
            "The walls are thin, and the shear stress is even through their thickness.",
            "The section is free to warp and keeps its shape.",
            "Each cell has outer walls of one thickness.",
        ),
        limitations=(
            "Fins and screw ports add little to the stiffness and are left out.",
            ("Walls of a cell with different thickness: enter a length s = t·Σ(s/t) with the smallest thickness t."),
        ),
        sources=(
            Source(
                title="Bredt-Batho torsion of thin-walled sections with several cells (own derivation)",
                license_status="own_derivation",
                note=(
                    "All cells twist by the same angle. The shear flow is constant round each cell, and the flows "
                    "of two cells are subtracted in their common wall."
                ),
            ),
        ),
        related=(
            "mechanical/G-3509",
            "mechanical/A-1401",
            "mechanical/A-3601",
        ),
        formula=_formula,
    )
)
