"""mechanical/L-3205 — force coefficient of rectangular sections, EN 1991-1-4 7.6."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._en_wind import END_EFFECT, PEAK_PRESSURE, en1991_1_4, interpolate, length

CALC_ID = "mechanical/L-3205"
# Corner points and labelled values of Figure 7.23; straight lines on a logarithmic d/b axis.
POINTS = ((0.2, 2.0), (0.6, 2.35), (0.7, 2.4), (1.0, 2.1), (2.0, 1.65), (5.0, 1.0), (10.0, 0.9))
LOG_POINTS = tuple((math.log10(x), y) for x, y in POINTS)


def rectangle_coefficient(ratio: float) -> float:
    return interpolate(LOG_POINTS, math.log10(ratio))


def _formula(v, ctx):
    b, d, r = v["width"], v["depth"], v["corner_radius"]
    ratio = d / b
    psi_r = 1.0
    if r is not None and r > 0.0:
        if abs(ratio - 1.0) > 1e-6:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the reduction for rounded corners is given for square sections only.",
                hint="Leave corner_radius out for a rectangle.",
            )
        if r > 0.5 * b * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope", f"{CALC_ID}: the corner radius is more than half the width.", hint="r ≤ b/2."
            )
        psi_r = interpolate(((0.0, 1.0), (0.2, 0.5)), r / b)
        if r / b > 0.4:
            ctx.warn("beyond_figure", "r/b is above 0.4 where Figure 7.24 ends; ψ_r = 0.5 was kept.")
    if ratio < 0.2:
        ctx.warn("plate_like", "d/b is below 0.2: lift at some wind angles may raise c_f by up to 25 % (7.6(3)).")
    c0 = rectangle_coefficient(ratio)
    cf = c0 * psi_r * v["end_effect_factor"]
    line = cf * v["velocity_pressure"] * b
    out = {
        "force_coefficient": cf,
        "basic_coefficient": c0,
        "corner_factor": psi_r,
        "line_load": line,
        "depth_ratio": ratio,
    }
    if v["length"] is not None:
        out["wind_force"] = line * v["length"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Force coefficient of rectangular sections (EN 1991-1-4)",
        version="1.0.0",
        summary=(
            "Force coefficient c_f = c_f,0 ψ_r ψ_λ of a member or slender building with a rectangular section and "
            "wind normal to a face (EN 1991-1-4 7.6): c_f,0 by d/b from Figure 7.23, the reduction for rounded "
            "corners of square sections, and the wind load per metre."
        ),
        keywords=(
            "EN 1991-1-4",
            "force coefficient",
            "rectangular section",
            "square hollow section wind",
            "cf,0",
            "rounded corners",
            "欧标矩形截面力系数",
            "方管风荷载",
            "圆角折减",
        ),  # fmt: skip
        inputs=(
            length("width", "Width of the face normal to the wind.", "b"),
            length("depth", "Depth along the wind.", "d"),
            length("corner_radius", "Corner radius of a square section.", "r", required=False, zero=True),
            END_EFFECT,
            PEAK_PRESSURE,
            length("length", "Length of the member, for the total force.", "l", required=False),
        ),
        outputs=(
            Output("force_coefficient", "Force coefficient.", "1", "c_f"),
            Output("line_load", "Wind load per unit length.", "kN/m", "f_w"),
            Output("wind_force", "Wind force on the length.", "kN", "F_w"),
            Output("basic_coefficient", "Coefficient without free-end flow, sharp corners.", "1", "c_f,0"),
            Output("corner_factor", "Reduction for rounded corners.", "1", "ψ_r"),
            Output("depth_ratio", "Depth over width.", "1", "d/b", intermediate=True),
        ),
        formulas=(
            "c_f = c_f,0 ψ_r ψ_λ",
            "c_f,0 = 2.0 (d/b ≤ 0.2), 2.4 (0.7), 2.1 (1), 1.65 (2), 1.0 (5), 0.9 (d/b ≥ 10), linear in log d/b",
            "ψ_r = 1 − 2.5 r/b ≥ 0.5",
            "f_w = c_f q_p b, F_w = f_w l",
        ),
        assumptions=(
            "The structural factor c_s c_d is 1; multiply the load by it for flexible structures.",
            "Between the labelled points of Figure 7.23 the value is linear in the logarithm of d/b.",
        ),
        limitations=(
            "Wind normal to a face only.",
            "Figure 7.24 gives approximate upper bounds of ψ_r from low-turbulent flow.",
        ),
        sources=(
            en1991_1_4(
                "7.6, expressions (7.9) and (7.10), Figures 7.23 and 7.24",
                "Labelled values 2.0, 2.35, 2.4, 2.1, 1.65, 1.0 and 0.9 of Figure 7.23; ψ_r falls from 1 to 0.5 at "
                "r/b = 0.2.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-3213", "mechanical/L-3206", "mechanical/L-3208", "mechanical/L-3005"),
        formula=_formula,
    )
)
