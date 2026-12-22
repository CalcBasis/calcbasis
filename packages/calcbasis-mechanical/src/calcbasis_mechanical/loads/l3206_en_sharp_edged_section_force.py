"""mechanical/L-3206 — wind force on sharp-edged sections, EN 1991-1-4 7.7."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en_wind import END_EFFECT, PEAK_PRESSURE, en1991_1_4, length

CALC_ID = "mechanical/L-3206"


def _formula(v, ctx):
    cf = v["basic_coefficient"] * v["end_effect_factor"]
    fx = cf * v["velocity_pressure"] * v["width"]
    fy = cf * v["velocity_pressure"] * v["depth"]
    out = {"force_coefficient": cf, "line_load_x": fx, "line_load_y": fy}
    if v["length"] is not None:
        out.update({"wind_force_x": fx * v["length"], "wind_force_y": fy * v["length"]})
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wind force on sharp-edged sections (EN 1991-1-4)",
        version="1.0.0",
        summary=(
            "Wind load on rolled and other sharp-edged sections (I, H, L, T, channels, plates, cruciforms) with the "
            "recommended force coefficient 2.0 of EN 1991-1-4 7.7 times the end-effect factor, for wind along the "
            "x-direction (area l·b) and the y-direction (area l·d)."
        ),
        keywords=(
            "EN 1991-1-4",
            "sharp edged section",
            "I-section wind load",
            "angle wind load",
            "force coefficient 2.0",
            "欧标型钢力系数",
            "角钢风荷载",
            "锐边截面",
        ),  # fmt: skip
        inputs=(
            length("width", "Dimension b of the section normal to wind in x-direction.", "b"),
            length("depth", "Dimension d of the section normal to wind in y-direction.", "d"),
            PEAK_PRESSURE,
            END_EFFECT,
            Param(
                "basic_coefficient",
                "Force coefficient without free-end flow.",
                symbol="c_f,0",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=2.0,
                default_reason="Recommended value of 7.7(1) Note 1, meant as a safe value.",
            ),  # fmt: skip
            length("length", "Length of the member, for the total force.", "l", required=False),
        ),
        outputs=(
            Output("line_load_x", "Load per unit length, wind in x-direction.", "kN/m", "f_w,x"),
            Output("line_load_y", "Load per unit length, wind in y-direction.", "kN/m", "f_w,y"),
            Output("wind_force_x", "Force on the length, wind in x-direction.", "kN", "F_w,x"),
            Output("wind_force_y", "Force on the length, wind in y-direction.", "kN", "F_w,y"),
            Output("force_coefficient", "Force coefficient.", "1", "c_f"),
        ),
        formulas=("c_f = c_f,0 ψ_λ", "f_w,x = c_f q_p b", "f_w,y = c_f q_p d", "F_w = f_w l"),
        assumptions=("The structural factor c_s c_d is 1.",),
        limitations=("One value for all shapes; wind-tunnel values for a given shape can be lower.",),
        sources=(
            en1991_1_4(
                "7.7, expressions (7.11) and (7.12), Figure 7.25",
                "c_f,0 = 2.0 for all elements without free-end flow; reference areas l·b and l·d.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-3213", "mechanical/L-3205", "mechanical/L-3005"),
        formula=_formula,
    )
)
