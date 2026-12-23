"""mechanical/C-6603 — Lateral resistance of a pile in a group (JGJ 94)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj94, not_negative, positive, zero
from ._ground import _between as between
from ._piles import SCOPE

CALC_ID = "mechanical/C-6603"

_DEPTHS = 2.4, 2.6, 2.8, 3.0, 3.5, 4.0
_HOLD = {"movement": (2.58, 2.34, 2.20, 2.13, 2.07, 2.05), "strength": (1.44, 1.57, 1.71, 1.82, 2.00, 2.07)}


def _formula(v, ctx):
    single, along, across = v["single_resistance"], v["rows_along"], v["piles_across"]
    number = along * across
    ratio = v["spacing"] / v["pile_size"]
    if v["reduced_depth"] < 2.4 * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: α·h = {v['reduced_depth']:.3g} is below 2.4, where Table 5.7.3-1 ends.",
            hint="So short a pile turns as a stiff body.",
        )
    if number < 2:
        raise CalcError("out_of_scope", f"{CALC_ID}: this is a single pile.", hint="Use C-6601.")
    if ratio <= 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the piles overlap.",
            hint="spacing runs from axis to axis, in m like pile_size.",
        )
    mutual = min(ratio ** (0.015 * across + 0.45) / (0.15 * along + 0.10 * across + 1.9), 1.0)
    hold = between(v["reduced_depth"], _DEPTHS, _HOLD[v["governed_by"]])
    front = (
        v["soil_growth"]
        * v["movement"]
        / 1000.0
        * (v["cap_width"] + 1.0)
        * v["cap_height"] ** 2
        / (2.0 * number * single)
    )
    quake = v["load_case"] == "earthquake" and ratio <= 6.0 * (1.0 + 1e-9)
    pressed = v["cap_soil_load"]
    if quake and pressed > 0.0:
        ctx.warn("no_base_friction", "In an earthquake the friction below the cap does not count.")
    base = 0.0 if quake else v["friction_factor"] * pressed / (number * single)
    total = mutual * hold + front + base
    bearing = total * single
    result = {
        "resistance": bearing,
        "group_resistance": number * bearing,
        "group_factor": total,
        "mutual_factor": mutual,
        "hold_factor": hold,
        "front_factor": front,
        "base_factor": base,
        "spacing_ratio": ratio,
    }
    if v["load"] is not None:
        result["utilization"] = use = 100.0 * v["load"] / (number * bearing)
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is {use:.4g} % of the resistance.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Lateral resistance of a pile in a group (JGJ 94)",
        version="1.0.0",
        summary="Lateral resistance of a pile in a group with the shading of the piles, the hold of the cap, the soil in front of the cap and the friction below it, to JGJ 94-2008, 5.7.3.",
        keywords=(
            "sideways load on a pile group",
            "how much sideways load a pile group takes",
            "群桩能承受的水平力",
            "lateral pile group",
            "group effect lateral",
            "pile group efficiency",
            "cap passive resistance",
            "cap friction",
            "shadowing",
            "群桩水平承载力",
            "群桩效应综合系数",
            "桩的相互影响效应系数",
            "桩顶约束效应系数",
            "承台侧向土抗力",
            "承台底摩阻",
            "JGJ 94",
        ),
        inputs=(
            positive(
                "single_resistance",
                "Characteristic lateral resistance of a single pile with a free head (C-6601).",
                "kN",
                "R_ha",
            ),
            Param(
                "governed_by",
                "What sets the resistance of the single pile: the movement of its head, or the strength of the pile (bored piles with less than 0.65 % steel).",
                kind="choice",
                choices=("movement", "strength"),
            ),
            Param(
                "rows_along",
                "Number of piles in the direction of the load.",
                unit="1",
                symbol="n_1",
                whole=True,
                hard_min=1.0,
            ),
            Param("piles_across", "Number of piles across the load.", unit="1", symbol="n_2", whole=True, hard_min=1.0),
            positive("spacing", "Distance between pile axes in the direction of the load.", "m", "s_a"),
            positive("pile_size", "Diameter, or side of a square pile.", "m", "d"),
            positive(
                "reduced_depth", "Length of the pile in the soil times its deformation factor (C-6601).", "1", "α·h"
            ),
            Param(
                "load_case",
                "What causes the lateral load. In an earthquake the friction below the cap falls away for spacings up to 6 diameters.",
                kind="choice",
                choices=("usual", "earthquake"),
            ),
            zero(
                "soil_growth",
                "Growth of the soil reaction with depth at the side of the cap (Table 5.7.5). Give 0 for loose fill.",
                "kN/m**4",
                "m",
                "the soil in front of the cap does not count",
            ),
            Param(
                "movement",
                "Movement of the cap. For movement: 10 mm, or 6 mm for sensitive structures. For strength: the movement at the resistance from C-6601.",
                unit="mm",
                symbol="χ_0a",
                default=6.0,
                default_reason="the smaller of the two values of the code",
                hard_min=0.0,
                hard_max=10.0,
            ),
            not_negative("cap_width", "Width of the cap across the load.", "m", "B_c"),
            not_negative("cap_height", "Height of the cap in the soil.", "m", "h_c"),
            zero(
                "cap_soil_load",
                "Vertical load that the soil below the cap takes: η_c·f_ak·(A − n·A_ps) (C-6003).",
                "kN",
                "P_c",
                "no friction below the cap",
            ),
            Param(
                "friction_factor",
                "Friction between the cap and the soil (Table 5.7.3-2).",
                unit="1",
                symbol="μ",
                default=0.25,
                default_reason="the smallest value of the table",
                hard_min=0.0,
                hard_max=0.75,
            ),
            positive("load", "Lateral load on the whole cap, characteristic value, for a check.", "kN", "H_k", False),
        ),
        outputs=(
            Output("resistance", "Characteristic lateral resistance of a pile in the group.", "kN", "R_h"),
            Output("group_resistance", "Resistance of the whole group.", "kN", "R_g"),
            Output("utilization", "Load over the resistance of the group.", "percent", "η"),
            Output("group_factor", "Factor for the whole group effect.", "1", "η_h"),
            Output("mutual_factor", "Factor for the shading of the piles.", "1", "η_i"),
            Output("hold_factor", "Factor for the hold of the pile heads in the cap.", "1", "η_r"),
            Output("front_factor", "Part of the soil in front of the cap.", "1", "η_l"),
            Output("base_factor", "Part of the friction below the cap.", "1", "η_b"),
            Output("spacing_ratio", "Spacing over pile size.", "1", "s_a/d"),
        ),
        formulas=(
            "R_h = η_h·R_ha, R_g = n_1·n_2·R_h",
            "η_h = η_i·η_r + η_l + η_b",
            "η_i = (s_a/d)^(0.015·n_2 + 0.45)/(0.15·n_1 + 0.10·n_2 + 1.9) ≤ 1",
            "η_l = m·χ_0a·(B_c + 1)·h_c²/(2·n_1·n_2·R_ha)",
            "η_b = μ·P_c/(n_1·n_2·R_ha); earthquake and s_a/d ≤ 6: η_b = 0",
            "η = H_k/R_g",
        ),
        assumptions=(
            "η_r comes from Table 5.7.3-1 for heads that reach 50 to 100 mm into the cap, with straight lines between its values.",
            "η_i counts with no more than 1. The code does not print this limit.",
            "B_c is in metres.",
        ),
        limitations=(
            SCOPE,
            "Not for a single row that is loaded across the row, and not with a large moment on the cap.",
            "The soil at the side of the cap must be undisturbed or well compacted.",
            "For permanent or seismic loads correct R_ha first, as mechanical/C-6601 does.",
        ),
        sources=(jgj94("5.7.3, Tables 5.7.3-1 and 5.7.3-2", "All formulas and factors."),),
        related=(
            "mechanical/C-6601",
            "mechanical/C-6602",
            "mechanical/C-6003",
            "mechanical/C-6109",
        ),
        formula=_formula,
    )
)
