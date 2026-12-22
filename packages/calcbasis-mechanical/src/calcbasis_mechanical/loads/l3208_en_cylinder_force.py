"""mechanical/L-3208 — force coefficient of circular cylinders, EN 1991-1-4 7.9.2 and 7.9.3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en_wind import (
    DENSITY,
    END_EFFECT,
    PEAK_PRESSURE,
    ROUGHNESS,
    VISCOSITY,
    cylinder_coefficient,
    en1991_1_4,
    length,
    peak_velocity,
)

CALC_ID = "mechanical/L-3208"


def _formula(v, ctx):
    b = v["diameter"]
    velocity = peak_velocity(v["velocity_pressure"], v["air_density"])
    re = b * velocity / v["kinematic_viscosity"]
    kb = v["surface_roughness"] / 1000.0 / b
    if v["cylinder"] == "stranded_cable":
        c0 = 1.2
    else:
        c0 = cylinder_coefficient(re, kb)
        if re > 1e7:
            ctx.warn("beyond_figure", "Re is above 10⁷ where Figure 7.28 ends; its expression was continued.")
        if kb > 1e-2:
            ctx.warn("rough", "k/b is above 10⁻², the roughest curve of Figure 7.28; its expression was continued.")
    if v["clearance"] is not None and v["clearance"] < 1.5 * b:
        ctx.warn("near_surface", "The cylinder is closer than 1.5 b to a plane surface: special advice is needed.")
    cf = c0 * v["end_effect_factor"]
    line = cf * v["velocity_pressure"] * b
    out = {
        "force_coefficient": cf,
        "basic_coefficient": c0,
        "line_load": line,
        "reynolds_number": re,
        "relative_roughness": kb,
        "peak_velocity": velocity,
    }
    if v["length"] is not None:
        out["wind_force"] = line * v["length"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Force coefficient of circular cylinders (EN 1991-1-4)",
        version="1.0.0",
        summary=(
            "Force coefficient of pipes, chimneys, tanks and round members by EN 1991-1-4 7.9.2: c_f,0 from the "
            "Reynolds number at the peak wind velocity and the relative roughness k/b (Figure 7.28), 1.2 for stranded "
            "cables, times the end-effect factor, and the wind load per metre."
        ),
        keywords=(
            "EN 1991-1-4",
            "circular cylinder",
            "force coefficient",
            "Reynolds number",
            "pipe wind load",
            "chimney wind load",
            "surface roughness k/b",
            "欧标圆柱力系数",
            "圆管风荷载",
            "雷诺数",
        ),  # fmt: skip
        inputs=(
            Param(
                "cylinder",
                "smooth_or_rough (pipe, chimney, tank) or stranded_cable.",
                kind="choice",
                choices=("smooth_or_rough", "stranded_cable"),
                default="smooth_or_rough",
                default_reason="Pipes and chimneys are the common case.",
            ),  # fmt: skip
            length("diameter", "Outer diameter.", "b"),
            ROUGHNESS,
            PEAK_PRESSURE,
            END_EFFECT,
            length("length", "Length of the cylinder, for the total force.", "l", required=False),
            length("clearance", "Clear distance to a plane surface.", "z_g", required=False, zero=True),
            DENSITY,
            VISCOSITY,
        ),
        outputs=(
            Output("force_coefficient", "Force coefficient.", "1", "c_f"),
            Output("line_load", "Wind load per unit length.", "kN/m", "f_w"),
            Output("wind_force", "Wind force on the length.", "kN", "F_w"),
            Output("basic_coefficient", "Coefficient without free-end flow.", "1", "c_f,0"),
            Output("reynolds_number", "Reynolds number at the peak velocity.", "1", "Re"),
            Output("relative_roughness", "Relative roughness.", "1", "k/b", intermediate=True),
            Output("peak_velocity", "Peak wind velocity.", "m/s", "v_p", intermediate=True),
        ),
        formulas=(
            "Re = b v_p/ν, v_p = √(2 q_p/ρ)",
            "c_f,0 = max{min[1.2, 0.11/(Re/10⁶)^1.4]; 1.2 + 0.18 log(10 k/b)/(1 + 0.4 log(Re/10⁶)); 0.4}",
            "c_f = c_f,0 ψ_λ",
            "f_w = c_f q_p b, F_w = f_w l",
        ),
        assumptions=(
            "The structural factor c_s c_d is 1.",
            "k/b below 10⁻⁵ counts as 10⁻⁵; below Re = 10⁵ the coefficient stays 1.2.",
        ),
        limitations=(
            "Table 7.13 is for new surfaces; aged or corroded surfaces are rougher.",
            "For cylinders in a row use mechanical/L-3209.",
        ),
        sources=(
            en1991_1_4(
                "7.9.2, expressions (7.15), (7.19) and (7.20), Figure 7.28 with its two printed expressions",
                "c_f,0 as the envelope of the two expressions and the floor 0.4; 1.2 for stranded cables.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-3213", "mechanical/L-3209", "mechanical/L-3306", "mechanical/L-3205"),
        formula=_formula,
    )
)
