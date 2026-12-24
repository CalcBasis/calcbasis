"""mechanical/C-7004 — Punching of a pile cap by a single pile (JGJ 94)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50007, gb55003, jgj94, not_negative, positive, punching_depth_factor
from ._pile_cap import NET_LOADS, RULES, SCOPE, clamp

CALC_ID = "mechanical/C-7004"
_NEEDS = {
    "rectangular_corner": ("edge_x", "edge_y", "gap_x", "gap_y"),
    "triangle_corner": ("edge_x", "gap_x", "corner_angle"),
    "inner_pile": ("pile_width",),
}
_ALL = ("edge_x", "edge_y", "gap_x", "gap_y", "corner_angle", "pile_width")


def _formula(v, ctx):
    kind = v["pile_place"]
    for name in _ALL:
        needed, given = name in _NEEDS[kind], v[name] is not None
        if needed and not given:
            raise CalcError(
                "missing_input", f"{CALC_ID}: {kind} needs {name}.", hint=f"Give {', '.join(_NEEDS[kind])}."
            )
        if given and not needed:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: {name} does not belong to {kind}.",
                hint=f"Give only {', '.join(_NEEDS[kind])}.",
            )
    h0 = v["effective_depth"] / 1000.0
    if h0 * 1000.0 >= v["height"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="effective_depth is the height less cover and half a bar.",
        )
    low = 0.25 if v["code"] == "jgj94" else 0.2
    depth = punching_depth_factor(v["height"])
    unit = depth * v["tensile_strength"] * h0 * 1000.0

    def part(gap):
        ratio = clamp(gap / h0, low, 1.0)
        return ratio, 0.56 / (ratio + 0.2), min(gap, h0)

    result = {}
    if kind == "inner_pile":
        capacity = 2.8 * (v["pile_width"] + h0) * unit
    elif kind == "triangle_corner":
        ratio, factor, reach = part(v["gap_x"])
        capacity = factor * (2.0 * v["edge_x"] + reach) * math.tan(math.radians(v["corner_angle"]) / 2.0) * unit
        result = {"ratio_x": ratio, "factor_x": factor}
    else:
        rx, bx, ax = part(v["gap_x"])
        ry, by, ay = part(v["gap_y"])
        capacity = (bx * (v["edge_y"] + ay / 2.0) + by * (v["edge_x"] + ax / 2.0)) * unit
        result = {"ratio_x": rx, "factor_x": bx, "ratio_y": ry, "factor_y": by}
    use = 100.0 * v["pile_load"] / capacity
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("punching_exceeded", f"The pile uses {use:.4g} % of the strength: make the cap thicker.")
    return {"utilization": use, "capacity": capacity, **result, "depth_factor": depth}


register(
    Calculation(
        id=CALC_ID,
        name="Punching of a pile cap by a single pile (JGJ 94)",
        version="1.0.0",
        summary="Strength of a pile cap against one pile that punches up through it: a corner pile of a rectangular or a triangular cap, or an inner pile below a thick slab, to JGJ 94-2008, 5.9.8, and GB 50007-2011, 8.5.19.",
        keywords=(
            "corner pile",
            "pile punching",
            "pile cap",
            "punching shear",
            "triangular pile cap",
            "raft on piles",
            "角桩冲切",
            "角桩对承台冲切",
            "三桩承台冲切",
            "基桩冲切",
            "筏形承台",
            "内部基桩",
            "冲切承载力",
            "JGJ 94",
            "GB 50007",
        ),
        inputs=(
            Param(
                "pile_place",
                "Where the pile stands: at a corner of a rectangular cap, at a corner of a triangular cap on three piles, or inside a slab on many piles.",
                kind="choice",
                choices=("rectangular_corner", "triangle_corner", "inner_pile"),
                default="rectangular_corner",
                default_reason="most caps have four or more piles",
            ),
            positive(
                "pile_load",
                "Design load of the pile, without the weight of the cap and of the soil on it.",
                "kN",
                "N_l",
            ),
            positive(
                "edge_x",
                "Distance from the inner edge of the pile to the outer edge of the cap along x. For a triangular cap to the tip of the full triangle, along its side.",
                "m",
                "c_1",
                False,
            ),
            positive("edge_y", "The same distance along y.", "m", "c_2", False),
            not_negative(
                "gap_x",
                "Distance along x from the inner edge of the pile to the 45 degree line at the top of the cap, or to the column face when it is closer.",
                "m",
                "a_1x",
                False,
            ),
            not_negative("gap_y", "The same distance along y.", "m", "a_1y", False),
            positive("corner_angle", "Angle of the triangular cap at this corner.", "deg", "θ", False, hard_max=120.0),
            positive(
                "pile_width", "Side of a square inner pile. For a round pile 0.8 times the diameter.", "m", "b_p", False
            ),
            positive("effective_depth", "Effective depth of the cap at its outer edge.", "mm", "h_0"),
            positive("height", "Height of the cap there.", "mm", "h"),
            positive("tensile_strength", "Design tensile strength of the concrete (C-1401).", "MPa", "f_t"),
            RULES,
        ),
        outputs=(
            Output("utilization", "Load of the pile over the strength.", "percent", "η"),
            Output("capacity", "Punching strength.", "kN", "N_R"),
            Output("ratio_x", "Distance over depth along x, within its limits.", "1", "λ_1x"),
            Output("ratio_y", "Distance over depth along y, within its limits.", "1", "λ_1y"),
            Output("factor_x", "Punching factor along x.", "1", "β_1x"),
            Output("factor_y", "Punching factor along y.", "1", "β_1y"),
            Output("depth_factor", "Factor for the height of the cap.", "1", "β_hp"),
        ),
        formulas=(
            "rectangular_corner: N_R = (β_1x·(c_2 + a_1y/2) + β_1y·(c_1 + a_1x/2))·β_hp·f_t·h_0",
            "triangle_corner: N_R = β_1x·(2·c_1 + a_1x)·tan(θ/2)·β_hp·f_t·h_0",
            "inner_pile: N_R = 2.8·(b_p + h_0)·β_hp·f_t·h_0",
            "β_1x = 0.56/(λ_1x + 0.2), β_1y = 0.56/(λ_1y + 0.2)",
            "λ_1x = a_1x/h_0, λ_1y = a_1y/h_0, from 0.25 (gb50007: 0.2) to 1.0",
            "β_hp = 1.0 up to h = 800 mm, 0.9 from 2000 mm, linear between",
            "η = N_l/N_R",
        ),
        assumptions=(
            NET_LOADS,
            "Round piles count as squares with a side of 0.8 times their diameter.",
            "A gap above h_0 counts as h_0, since the crack rises at 45 degrees.",
        ),
        limitations=(
            SCOPE,
            "Check the corner pile with the largest load. In a triangular cap check the corner at the top and those at the base.",
            "A group of piles below a stiff core or between walls needs a check of the whole group as well (5.9.8).",
            "The check below the column is C-7003.",
        ),
        sources=(
            jgj94("5.9.8", "Corner piles of caps on four or three piles, and inner piles below a slab."),
            gb50007("8.5.19", "The same check for corner piles, with its limits."),
            gb55003("6.2.2", "Requires the check below the column and at the piles."),
        ),
        related=(
            "mechanical/C-7003",
            "mechanical/C-7006",
            "mechanical/C-7002",
            "mechanical/C-6001",
        ),
        formula=_formula,
    )
)
