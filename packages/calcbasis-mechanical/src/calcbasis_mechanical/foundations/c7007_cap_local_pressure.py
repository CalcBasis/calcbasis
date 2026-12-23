"""mechanical/C-7007 — Pile cap: local pressure and earthquake factors."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._concrete import CONCRETE, gb50010
from ._gb import jgj94, positive
from ._pile_cap import SCOPE

CALC_ID = "mechanical/C-7007"

_FACTORS = {"bending_use": 0.75, "punching_use": 0.85, "shear_use": 0.85}


def _place(sides, edges, round_, strength):
    """Resistance in kN and the gain of a loaded area with its sides in m."""
    if round_:
        reach = min(sides[0], *edges)
        area, base = math.pi * sides[0] ** 2 / 4.0, math.pi * (sides[0] + 2.0 * reach) ** 2 / 4.0
    else:
        short = min(sides)
        area = sides[0] * sides[1]
        base = math.prod(s + 2.0 * min(short, e) for s, e in zip(sides, edges, strict=True))
    gain = math.sqrt(base / area)
    return gain * strength * area, gain


def _formula(v, ctx):
    weak = 0.85 * CONCRETE[v["cap_concrete"]][0] * 1000.0
    edges = [(v[c] - v[s]) / 2.0 for c, s in (("cap_x", "column_x"), ("cap_y", "column_y"))]
    if min(edges) < 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: the column is wider than the cap.", hint="All sizes are in m.")
    top, top_gain = _place((v["column_x"], v["column_y"]), edges, False, weak)
    size, edge = v["pile_size"], v["pile_edge"] - v["pile_size"] / 2.0
    if edge < 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the pile sticks out of the cap.",
            hint="pile_edge runs from the axis of the pile to the nearest edge of the cap.",
        )
    low, low_gain = _place((size, size), (edge, edge), v["shape"] == "round", weak)
    uses = [100.0 * v["column_load"] / top, 100.0 * v["pile_load"] / low]
    result = {
        "column_capacity": top,
        "column_use": uses[0],
        "pile_capacity": low,
        "pile_use": uses[1],
        "column_gain": top_gain,
        "pile_gain": low_gain,
    }
    for name, factor in _FACTORS.items():
        if v[name] is not None:
            result["seismic_" + name] = factor * v[name]
            uses.append(factor * v[name])
    use = max(uses)
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "overloaded",
            f"The largest use is {use:.4g} %. Bars below the column or above the pile (C-1408), or better concrete, raise the local resistance.",
        )
    return {"utilization": use, **result}


register(
    Calculation(
        id=CALC_ID,
        name="Pile cap: local pressure and earthquake factors",
        version="1.0.0",
        summary="Local pressure of the column and of a pile on a cap of weaker concrete, and the uses of the other cap checks in an earthquake, to JGJ 94-2008, 5.9.15 and 5.9.16, with GB/T 50010.",
        keywords=(
            "承台混凝土等级低于柱子",
            "column concrete stronger than the pile cap",
            "local pressure pile cap",
            "bearing on concrete",
            "column on cap",
            "seismic adjustment factor",
            "weaker concrete in cap",
            "承台局部受压",
            "承台抗震验算",
            "承载力抗震调整系数",
            "柱下局部受压",
            "桩顶局部受压",
            "γRE",
            "JGJ 94",
        ),
        inputs=(
            Param(
                "cap_concrete",
                "Concrete grade of the cap. The check is needed when it is weaker than the concrete of the column or the piles.",
                kind="choice",
                choices=tuple(CONCRETE),
                symbol="C",
            ),
            positive("cap_x", "Size of the cap along x.", "m", "L_x"),
            positive("cap_y", "Size of the cap along y.", "m", "L_y"),
            positive("column_x", "Side of the column along x.", "m", "h_c"),
            positive("column_y", "Side of the column along y.", "m", "b_c"),
            positive("column_load", "Design load of the column.", "kN", "N_c"),
            Param(
                "shape",
                "Section of the pile.",
                kind="choice",
                choices=("round", "square"),
                default="round",
                default_reason="most piles are round",
            ),
            positive("pile_size", "Diameter, or side of a square pile.", "m", "d"),
            positive("pile_edge", "Smallest distance from the axis of a pile to the edge of the cap.", "m", "a_e"),
            positive("pile_load", "Largest design load of a pile.", "kN", "N_p"),
            positive(
                "bending_use",
                "Bending of the cap for the seismic combination: moment over the static resistance.",
                "percent",
                "u_m",
                False,
            ),
            positive(
                "punching_use",
                "Punching of the cap for the seismic combination: load over the static resistance.",
                "percent",
                "u_p",
                False,
            ),
            positive(
                "shear_use",
                "Shear of the cap for the seismic combination: shear over the static resistance.",
                "percent",
                "u_v",
                False,
            ),
        ),
        outputs=(
            Output("utilization", "Largest use.", "percent", "η"),
            Output("column_capacity", "Local resistance of the cap below the column.", "kN", "F_c"),
            Output("column_use", "Load of the column over it.", "percent", "η_c"),
            Output("pile_capacity", "Local resistance of the cap above a pile.", "kN", "F_p"),
            Output("pile_use", "Load of the pile over it.", "percent", "η_p"),
            Output("column_gain", "Gain of strength below the column.", "1", "β_lc"),
            Output("pile_gain", "Gain of strength above the pile.", "1", "β_lp"),
            Output("seismic_bending_use", "Use in bending with the earthquake factor.", "percent", "η_m"),
            Output("seismic_punching_use", "Use in punching with the earthquake factor.", "percent", "η_q"),
            Output("seismic_shear_use", "Use in shear with the earthquake factor.", "percent", "η_v"),
        ),
        formulas=(
            "F = β_l·0.85·f_c·A_l, β_l = √(A_b/A_l)",
            "A_b: loaded area with the short side added all round, at most to the edge",
            "η_c = N_c/F_c, η_p = N_p/F_p",
            "γ_RE: 0.75 bending, 0.85 punching and shear, 1.0 local pressure",
            "η_m = 0.75·u_m, η_q = 0.85·u_p, η_v = 0.85·u_v",
        ),
        assumptions=(
            "The column stands in the middle of the cap and presses evenly.",
            "The cap has no mesh or spiral below the column and above the pile, so it counts as plain concrete.",
            "The pile counts as standing at a corner: the distance to the edge is the same on both sides.",
        ),
        limitations=(
            SCOPE,
            "In an earthquake the forces on the cap must be the adjusted ones of the superstructure.",
            "GB 50011-2010, 5.4.2, was replaced on 2022-01-01 by GB 55002-2021. The factors here are those of GB/T 50010, Table 11.1.6.",
        ),
        sources=(
            jgj94("5.9.15, 5.9.16", "When local pressure and the earthquake are checked."),
            gb50010("D.2.1 and D.5.1", "Local pressure on plain concrete."),
            gb50010("Table 11.1.6", "Earthquake factors."),
        ),
        related=(
            "mechanical/C-1408",
            "mechanical/C-7001",
            "mechanical/C-7003",
            "mechanical/C-7006",
        ),
        formula=_formula,
    )
)
