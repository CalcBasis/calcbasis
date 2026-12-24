"""mechanical/R-5411 — Overhanging part of a tall building in an earthquake (JGJ 3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ..loads._gb_seismic_sources import gb55002
from ._beam import (
    jgj3,
    statics,
)
from ._wall import SCOPE_WALL

CALC_ID = "mechanical/R-5411"
QUAKE_SHARE = {"0.15g": 0.08, "0.20g": 0.10, "0.30g": 0.15, "0.40g": 0.20}  # Table 4.3.15 of JGJ 3


def _formula(v, ctx):
    share = QUAKE_SHARE[v["acceleration"]]
    if v["analysis_factor"] is not None:
        share = max(share, v["analysis_factor"])
    span, spread, tip = v["span"], v["gravity_load"], v["end_load"]
    moment = spread * span**2 / 2.0 + tip * span
    shear = spread * span + tip
    result = {
        "vertical_factor": share,
        "vertical_force": share * shear,
        "gravity_moment": moment,
        "gravity_shear": shear,
        "quake_moment": share * moment,
        "quake_shear": share * shear,
        "design_moment": v["dead_factor"] * moment + v["quake_factor"] * share * moment,
        "design_shear": v["dead_factor"] * shear + v["quake_factor"] * share * shear,
    }
    if v["rare_vertical_moment"] is not None:
        total = moment + 0.4 * v["rare_horizontal_moment"] + v["rare_vertical_moment"]
        result["rare_moment"] = total
        if v["strength"] is not None:
            result["utilization"] = 100.0 * total / v["strength"]
            if total > v["strength"] * (1.0 + 1e-9):
                ctx.warn("too_weak", "The main member yields in a rare earthquake.")
    elif v["strength"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: strength needs rare_vertical_moment.",
            hint="The check is for a rare earthquake, 3.11.3.",
        )
    if span > 5.0 and v["analysis_factor"] is None:
        ctx.warn(
            "vertical_analysis",
            "Above 5 m of overhang the vertical earthquake effects should come from a time history or response spectrum analysis, 4.3.14. The force here is then the least value.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Overhanging part of a tall building in an earthquake (JGJ 3)",
        version="1.0.0",
        summary="Vertical earthquake force on a cantilever that carries storeys, its moments and shear, and the check of the main member in a rare earthquake, to JGJ 3, 10.6.4, 4.3.15 and 3.11.3.",
        keywords=(
            "cantilever",
            "overhang",
            "vertical earthquake",
            "tall building",
            "rare earthquake",
            "JGJ 3",
            "悬挑结构",
            "长悬臂",
            "竖向地震作用",
            "大震不屈服",
        ),
        inputs=(
            Param(
                "acceleration",
                "Design ground acceleration of the place: 0.15g for intensity 7, 0.20g and 0.30g for 8, 0.40g for 9.",
                kind="choice",
                choices=("0.15g", "0.20g", "0.30g", "0.40g"),
            ),
            positive("span", "Length of the overhang.", "m", "l"),
            not_negative(
                "gravity_load",
                "Gravity load along the main member in an earthquake: weight and the part of the live load that counts.",
                "kN/m",
                "g_E",
            ),
            Param(
                "end_load",
                "Gravity load at the free end, such as a facade or columns.",
                unit="kN",
                symbol="G_E",
                default=0.0,
                default_reason="no load at the end",
                hard_min=0.0,
            ),
            not_negative(
                "analysis_factor",
                "Vertical earthquake effect over the gravity effect from an analysis, if there is one.",
                "1",
                "α_a",
                False,
            ),
            Param(
                "dead_factor",
                "Partial factor of the gravity load.",
                unit="1",
                symbol="γ_G",
                default=1.3,
                default_reason="GB 55002, Table 4.3.2-1",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "quake_factor",
                "Partial factor of the vertical earthquake as the main action.",
                unit="1",
                symbol="γ_Ev",
                default=1.4,
                default_reason="GB 55002, Table 4.3.2-2",
                hard_min=0.5,
                hard_max=1.5,
            ),
            Param(
                "rare_horizontal_moment",
                "Characteristic moment from the horizontal rare earthquake.",
                unit="kN*m",
                symbol="M_Eh",
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            not_negative(
                "rare_vertical_moment",
                "Characteristic moment from the vertical rare earthquake.",
                "kN*m",
                "M_Ev",
                False,
            ),
            positive(
                "strength",
                "Moment strength of the main member with the characteristic strengths.",
                "kN*m",
                "R_k",
                False,
            ),
        ),
        outputs=(
            Output("vertical_factor", "Vertical earthquake factor.", "1", "α_v"),
            Output("vertical_force", "Vertical earthquake force on the overhang, up or down.", "kN", "F_v"),
            Output("gravity_moment", "Moment at the support from gravity.", "kN*m", "M_G"),
            Output("gravity_shear", "Shear at the support from gravity.", "kN", "V_G"),
            Output("quake_moment", "Moment from the vertical earthquake.", "kN*m", "M_v"),
            Output("quake_shear", "Shear from the vertical earthquake.", "kN", "V_v"),
            Output("design_moment", "Design moment with gravity and the vertical earthquake.", "kN*m", "M"),
            Output("design_shear", "Design shear with both.", "kN", "V"),
            Output("rare_moment", "Moment in a rare earthquake.", "kN*m", "S"),
            Output("utilization", "This moment over the strength.", "percent", "η"),
        ),
        formulas=(
            "α_v = max(table value, α_a); table: 0.08 (0.15g), 0.10 (0.20g), 0.15 (0.30g), 0.20 (0.40g)",
            "F_v = α_v·(g_E·l + G_E)",
            "M_G = g_E·l²/2 + G_E·l, V_G = g_E·l + G_E",
            "M_v = α_v·M_G, V_v = α_v·V_G",
            "M = γ_G·M_G + γ_Ev·M_v, V = γ_G·V_G + γ_Ev·V_v",
            "S = M_G + 0.4·M_Eh + M_Ev ≤ R_k",
        ),
        assumptions=(
            "The overhang is a cantilever with an even load and a load at its end.",
            "The vertical earthquake force has the same pattern as the gravity load.",
        ),
        limitations=(
            SCOPE_WALL,
            "The vertical earthquake also acts upward. Give the bottom face bars for the case of little gravity load.",
            "Raise the seismic grade of the main members of the overhang, and of those next to it, by one step.",
            "The model of the building should let the floors of the overhang bend in their plane.",
        ),
        sources=(
            jgj3("10.6.4, 4.3.14, 4.3.15 and 3.11.3, Expression (3.11.3-3)", "Vertical earthquake and strength."),
            gb55002("4.3.2", "Partial factors."),
            statics,
        ),
        related=(
            "mechanical/R-5410",
            "mechanical/R-2904",
        ),
        formula=_formula,
    )
)
