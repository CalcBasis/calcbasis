"""mechanical/J-9103 — timber storeys or a timber roof on a concrete or masonry base in earthquakes (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005, missing, wrong

CALC_ID = "mechanical/J-9103"


def _formula(v, ctx):
    out = {}
    stiffness = v["lower_stiffness"], v["upper_stiffness"]
    roof = v["roof_weight"], v["wall_weight"], v["top_force"]
    if all(x is None for x in stiffness + roof):
        raise missing(CALC_ID, "nothing to calculate.", "Give the two stiffnesses, or the three values for the roof.")
    if any(x is None for x in stiffness) and any(x is not None for x in stiffness):
        raise missing(CALC_ID, "the method needs both stiffnesses.", "Give lower_stiffness and upper_stiffness.")
    if any(x is None for x in roof) and any(x is not None for x in roof):
        raise missing(CALC_ID, "the roof needs three values.", "Give roof_weight, wall_weight and top_force.")
    if stiffness[0] is not None:
        ratio = out["stiffness_ratio"] = stiffness[0] / stiffness[1]
        method = 1.0 if ratio < 4.0 else 2.0
        if ratio > 10.0:
            if v["whole_period"] is None or v["upper_period"] is None:
                raise missing(CALC_ID, "a stiff base also needs both periods.", "Give whole_period and upper_period.")
            if v["whole_period"] < v["upper_period"] * (1.0 - 1e-6):
                raise wrong(CALC_ID, "the whole swings faster than its upper part.", "Exchange or check the periods.")
            periods = out["period_ratio"] = v["whole_period"] / v["upper_period"]
            if periods <= 1.1 * (1.0 + 1e-9):
                method = 3.0
        out["method"] = method
    if roof[0] is not None:
        out["top_weight"] = roof[0] + roof[1] / 2.0
        out["roof_force"] = roof[0] / out["top_weight"] * roof[2]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Timber storeys or a timber roof on a concrete or masonry base in earthquakes (GB 50005)",
        version="1.0.0",
        summary="Chooses the earthquake method for timber storeys on a stiff base from the ratio of stiffness and periods, and gives the horizontal force on a light timber roof over a concrete or masonry building.",
        keywords=(
            "mixed building",
            "timber on concrete podium",
            "two-stage analysis",
            "base shear method",
            "timber roof",
            "组合建筑",
            "混合结构",
            "底部剪力法",
            "木屋盖",
            "刚度比",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param(
                "lower_stiffness",
                "Mean sway stiffness of the base. Give it with upper_stiffness to choose the method.",
                unit="kN/m",
                symbol="K_l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "upper_stiffness",
                "Mean sway stiffness of the timber storeys next to it.",
                unit="kN/m",
                symbol="K_u",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "whole_period",
                "First period of the whole building.",
                unit="s",
                symbol="T_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "upper_period",
                "First period of the timber part alone, on a rigid base.",
                unit="s",
                symbol="T_u",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "roof_weight",
                "Representative weight of the timber roof. Give it with the next two for the force on the roof.",
                unit="kN",
                symbol="G_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_weight",
                "Representative weight of the walls of the top storey.",
                unit="kN",
                symbol="G_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "top_force",
                "Characteristic earthquake force of the top storey.",
                unit="kN",
                symbol="F_Ek",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "method",
                "1: base shear method for the whole. 2: response spectrum for the whole. 3: base shear method for each part on its own.",
                "1",
                "m_E",
            ),
            Output("stiffness_ratio", "Stiffness of the base over that of the timber.", "1", "r_K"),
            Output("period_ratio", "Period of the whole over that of the timber part.", "1", "r_T"),
            Output("roof_force", "Horizontal force on the timber roof.", "kN", "F_E"),
            Output("top_weight", "Equivalent weight of the top mass.", "kN", "G_eq"),
        ),
        formulas=(
            "r_K = K_l/K_u, r_T = T_w/T_u",
            "m_E = 3 if r_K > 10 and r_T ≤ 1.1; 1 if r_K < 4; else 2",
            "G_eq = G_r + G_w/2",
            "F_E = G_r/G_eq·F_Ek",
        ),
        assumptions=("The timber part stands on top of the base and both follow the same axes.",),
        limitations=(
            GB_SCOPE,
            "The limit of 4 comes from the commentary to 9.5.1; the clause itself prefers the response spectrum method below a ratio of 10.",
            "With method 3 the base must also carry the base shear of the timber part.",
            "For the roof, the other storeys take 85 % of their representative weights and the earthquake force follows GB/T 50011.",
        ),
        sources=(gb50005("9.5.1 and 9.5.2", "Limits for a separate analysis, and equation 9.5.2."),),
        related=(
            "mechanical/J-9101",
            "mechanical/J-9102",
            "mechanical/J-7603",
            "mechanical/J-4101",
        ),
        formula=_formula,
    )
)
