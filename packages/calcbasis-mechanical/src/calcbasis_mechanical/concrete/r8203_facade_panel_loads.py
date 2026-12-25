"""mechanical/R-8203 — Loads and fixings of a precast facade panel (JGJ 1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ..loads._gb_live_sources import gb55001
from ..loads._gb_seismic_sources import gb50011, gb55002
from ._beam import (
    statics,
)
from .r8301_lifting_loads import jgj1

CALC_ID = "mechanical/R-8203"
# frequent earthquake, Table 5.1.4-1 of GB/T 50011, for each design acceleration
ALPHA = {"none": 0.0, "0.05g": 0.04, "0.10g": 0.08, "0.15g": 0.12, "0.20g": 0.16, "0.30g": 0.24}
DYNAMIC = 5.0


def _formula(v, ctx):
    wide, high = v["panel_width"], v["panel_height"]
    low, top = v["lower_fixing"], v["upper_fixing"]
    if not low < top <= high * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the upper fixings must lie above the lower ones and within the panel.",
            hint="Both heights count from the lower edge of the panel.",
        )
    if v["opening_area"] >= wide * high:
        raise CalcError("invalid_value", f"{CALC_ID}: the opening is as large as the panel.", hint="Areas are in m².")
    face = wide * high
    weight = v["unit_weight"] * v["thickness"] / 1e3 * (face - v["opening_area"]) + v["extra_weight"]
    alpha = ALPHA[v["acceleration"]]
    level = DYNAMIC * alpha * weight
    upright = 0.65 * level
    wind = v["wind_pressure"] * face
    gamma, wind_factor = v["dead_factor"], v["wind_factor"]
    main, side = v["seismic_factor"], v["side_seismic_factor"]
    # out of the plane, down, along the panel
    cases = [(wind_factor * wind, gamma * weight, 0.0)]
    if alpha > 0.0:
        cases.append((main * level + 0.2 * wind_factor * wind, gamma * weight + side * upright, 0.0))
        cases.append((0.2 * wind_factor * wind, gamma * weight + side * upright, main * level))
        cases.append((side * level + 0.2 * wind_factor * wind, gamma * weight + main * upright, 0.0))
    arm = top - low
    centre = v["centre_height"] if v["centre_height"] is not None else high / 2.0
    tip = v["eccentricity"]

    def fixings(out, down):
        head = (out * (centre - low) + down * tip) / arm
        back = (-out * (centre - low) + down * tip) / arm
        return max(abs(head), abs(back)), max(abs(out - head), abs(-out - back))

    upper, lower = (max(values) for values in zip(*(fixings(out, down) for out, down, _ in cases), strict=True))
    down = max(case[1] for case in cases)
    along = max(case[2] for case in cases)
    result = {
        "weight": weight,
        "wind_force": wind,
        "design_pressure": max(case[0] for case in cases) / face,
        "bearing_down": down / (1.0 if v["one_bearing"] == "yes" else 2.0),
        "bearing_out": lower / 2.0,
        "upper_out": upper / 2.0,
        "vertical_design": down,
        "eccentric_moment": down * tip,
    }
    if alpha > 0.0:
        result.update(
            {
                "seismic_force": level,
                "vertical_seismic_force": upright,
                "bearing_along": along / 2.0,
                "bearing_down_along": down / 2.0 + along * (centre - low) / v["bearing_distance"],
            }
        )
    if v["thickness"] < 100.0:
        ctx.warn("thin_panel", "A panel below 100 mm has little room for two layers of bars (10.3.2).")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Loads and fixings of a precast facade panel (JGJ 1)",
        version="1.0.0",
        summary="Design loads of a precast concrete panel hung on the outside of a building, from its weight, wind and earthquakes, and the forces in its two lower and upper fixings, to JGJ 1, 10.2.",
        keywords=(
            "facade panel",
            "cladding panel",
            "precast concrete",
            "wind load",
            "earthquake load",
            "panel fixing",
            "外挂墙板",
            "连接节点",
            "承重节点",
            "地震作用",
            "风荷载",
            "装配式",
            "JGJ 1",
        ),
        inputs=(
            positive("panel_width", "Width of the panel.", "m", "b_p"),
            positive("panel_height", "Height of the panel.", "m", "h_p"),
            positive("thickness", "Thickness of the concrete, both leaves together.", "mm", "t"),
            zero("opening_area", "Area of windows in the panel.", "m**2", "A_o", "no opening"),
            zero(
                "extra_weight", "Weight of windows, cladding and insulation on the panel.", "kN", "G_e", "concrete only"
            ),
            Param(
                "unit_weight",
                "Unit weight of the concrete.",
                unit="kN/m**3",
                symbol="γ",
                default=25.0,
                default_reason="reinforced concrete",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            not_negative(
                "wind_pressure",
                "Characteristic wind pressure or suction for cladding, the larger one (GB 50009).",
                "kPa",
                "w_k",
            ),
            Param(
                "acceleration",
                "Design acceleration of the ground at the site.",
                kind="choice",
                choices=("none", "0.05g", "0.10g", "0.15g", "0.20g", "0.30g"),
            ),
            not_negative(
                "lower_fixing",
                "Height of the two lower fixings above the lower edge. They carry the weight.",
                "m",
                "y_1",
            ),
            positive("upper_fixing", "Height of the two upper fixings above the lower edge.", "m", "y_2"),
            positive("bearing_distance", "Distance between the two lower fixings.", "m", "s_b"),
            not_negative(
                "eccentricity",
                "From the centre of the panel weight to the line of the bearings, out of the plane.",
                "m",
                "e",
            ),
            positive(
                "centre_height",
                "Height of the centre of the panel above the lower edge. Left out: half of the height.",
                "m",
                "y_c",
                False,
            ),
            Param(
                "one_bearing",
                "Whether one bearing alone may have to carry the weight, as can happen with panels that rock.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="both bearings carry",
            ),
            Param(
                "dead_factor",
                "Partial factor of the dead load.",
                unit="1",
                symbol="γ_G",
                default=1.3,
                default_reason="GB 55001, 3.1.13",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "wind_factor",
                "Partial factor of the wind.",
                unit="1",
                symbol="γ_w",
                default=1.5,
                default_reason="GB 55001, 3.1.13. JGJ 1 has 1.4",
                hard_min=1.4,
                hard_max=2.0,
            ),
            Param(
                "seismic_factor",
                "Partial factor of the main direction of the earthquake.",
                unit="1",
                symbol="γ_E",
                default=1.4,
                default_reason="GB 55002, 4.3.2. JGJ 1 has 1.3",
                hard_min=1.3,
                hard_max=2.0,
            ),
            Param(
                "side_seismic_factor",
                "Partial factor of the other direction at the same time.",
                unit="1",
                symbol="γ_E2",
                default=0.5,
                default_reason="GB 55002, 4.3.2",
                hard_min=0.0,
                hard_max=2.0,
            ),
        ),
        outputs=(
            Output("weight", "Weight of the panel, characteristic value.", "kN", "G_k"),
            Output("wind_force", "Wind force on the panel, characteristic value.", "kN", "W_k"),
            Output("seismic_force", "Level earthquake force, characteristic value.", "kN", "F_Ehk"),
            Output("vertical_seismic_force", "Upright earthquake force, characteristic value.", "kN", "F_Evk"),
            Output("design_pressure", "Design load at right angles to the panel.", "kPa", "q_d"),
            Output("vertical_design", "Largest downward force, design value.", "kN", "V_d"),
            Output("bearing_down", "Downward force on one lower fixing.", "kN", "V_1"),
            Output("bearing_down_along", "The same with an earthquake along the panel.", "kN", "V_1x"),
            Output("bearing_along", "Force along the panel on one lower fixing.", "kN", "H_1x"),
            Output("bearing_out", "Force out of the plane on one lower fixing.", "kN", "H_1"),
            Output("upper_out", "Force out of the plane on one upper fixing.", "kN", "H_2"),
            Output("eccentric_moment", "Moment of the weight about the bearings.", "kN*m", "M_e"),
        ),
        formulas=(
            "G_k = γ·t·(b_p·h_p − A_o) + G_e, W_k = w_k·b_p·h_p",
            "F_Ehk = 5·α_max·G_k, F_Evk = 0.65·F_Ehk, α_max = 0.04 to 0.24 for a frequent earthquake",
            "Out of the plane: Q = γ_w·W_k, or γ_E·F_Ehk + 0.2·γ_w·W_k; q_d = Q/(b_p·h_p)",
            "Downward: V = γ_G·G_k, or γ_G·G_k + γ_E2·F_Evk, or γ_G·G_k + γ_E·F_Evk",
            "Upper fixings: 2·H_2 = max|±Q·(y_c − y_1) + V·e|/(y_2 − y_1)",
            "Lower fixings: 2·H_1 = Q less the force of the upper fixings, both signs of Q",
            "V_1 = V_d/2, or V_d if one bearing carries all",
            "Earthquake along the panel: H_1x = γ_E·F_Ehk/2, V_1x = V_d/2 + γ_E·F_Ehk·(y_c − y_1)/s_b",
            "M_e = V_d·e",
        ),
        assumptions=(
            "Two lower fixings carry the weight. The upper fixings only hold the panel against tipping out.",
            "The forces along the panel go into the lower fixings only.",
            "The wind and the earthquake can act in both directions.",
        ),
        limitations=(
            "Follows JGJ 1-2014. No newer edition was found in December 2026; check before use.",
            "The table for α_max and the equation for F_Ehk are missing in the text we read. We used the definitions and the values for a frequent earthquake in GB/T 50011, 5.1.4.",
            "JGJ 1 is older than GB 55001 and GB 55002, so the factors here are those of the newer codes. With wind and earthquake together the wind counts with 0.2 as in JGJ 1.",
            "JGJ 1 asks for a factor of 1.35 on the weight for the fixings where the weight governs. GB 55001 has replaced it with 1.3.",
            "The fixings must also let the panel follow the drift of the storey. This is not checked.",
            "The panel itself needs a check in bending with q_d.",
        ),
        sources=(
            jgj1("10.2.1 to 10.2.5", "Actions and combinations."),
            gb50011("5.1.4", "Largest seismic coefficient."),
            gb55001("3.1.13", "Partial factors."),
            gb55002("4.3.2", "Partial factors of the earthquake."),
            statics,
        ),
        related=(
            "mechanical/R-8301",
            "mechanical/R-8304",
            "mechanical/R-2001",
        ),
        formula=_formula,
    )
)
