"""mechanical/L-3210 — wind force on spheres, EN 1991-1-4 7.10."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._en_wind import (
    DENSITY,
    PEAK_PRESSURE,
    ROUGHNESS,
    VISCOSITY,
    en1991_1_4,
    interpolate,
    length,
    peak_velocity,
)

CALC_ID = "mechanical/L-3210"
RE_START, RE_END = 3.8e5, 8.3e5  # ends of the falling line of Figure 7.30, read from the figure


def sphere_coefficient(re: float, roughness: float) -> float:
    """Figure 7.30, roughness = k/b."""
    falling = interpolate(((math.log10(RE_START), 0.6), (math.log10(RE_END), 0.2)), math.log10(re))
    level = 0.2 + 0.1 * (min(max(math.log10(max(roughness, 1e-5)), -5.0), -3.0) + 5.0)
    return max(falling, level)


def _formula(v, ctx):
    b, zg, qp = v["diameter"], v["clearance"], v["velocity_pressure"]
    re = b * peak_velocity(qp, v["air_density"]) / v["kinematic_viscosity"]
    kb = v["surface_roughness"] / 1000.0 / b
    if kb > 1e-3:
        ctx.warn("rough", "k/b is above 10⁻³, the roughest line of Figure 7.30; the value of that line was used.")
    cx = sphere_coefficient(re, kb)
    cz = 0.0
    if zg <= b / 2.0:
        cx *= 1.6
        cz = 0.60
    area = math.pi * b**2 / 4.0
    return {
        "wind_force": cx * qp * area,
        "vertical_force": cz * qp * area,
        "force_coefficient": cx,
        "vertical_coefficient": cz,
        "reference_height": zg + b / 2.0,
        "reynolds_number": re,
        "reference_area": area,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wind force on spheres (EN 1991-1-4)",
        version="1.0.0",
        summary=(
            "Along-wind and vertical wind force on a sphere such as a spherical tank by EN 1991-1-4 7.10: c_f,x from "
            "the Reynolds number and relative roughness (Figure 7.30), 1.6 times as much and an uplift coefficient of "
            "0.6 when the gap to the ground is not more than half the diameter."
        ),
        keywords=(
            "EN 1991-1-4",
            "sphere",
            "spherical tank wind load",
            "force coefficient sphere",
            "欧标球体力系数",
            "球罐风荷载 欧标",
        ),  # fmt: skip
        inputs=(
            length("diameter", "Diameter of the sphere.", "b"),
            length("clearance", "Clear distance between the ground and the sphere.", "z_g", zero=True),
            ROUGHNESS,
            PEAK_PRESSURE,
            DENSITY,
            VISCOSITY,
        ),
        outputs=(
            Output("wind_force", "Along-wind force.", "kN", "F_w,x"),
            Output("vertical_force", "Vertical force, upward.", "kN", "F_w,z"),
            Output("force_coefficient", "Along-wind force coefficient.", "1", "c_f,x"),
            Output("vertical_coefficient", "Vertical force coefficient.", "1", "c_f,z"),
            Output("reference_height", "Reference height.", "m", "z_e"),
            Output("reynolds_number", "Reynolds number at the peak velocity.", "1", "Re"),
            Output("reference_area", "Reference area.", "m^2", "A_ref", intermediate=True),
        ),
        formulas=(
            "Re = b √(2 q_p/ρ)/ν",
            "c_f,x from 0.6 (Re ≤ 3.8·10⁵) falling to 0.2, 0.3 or 0.4 for k/b = 10⁻⁵, 10⁻⁴ or 10⁻³; × 1.6 for z_g ≤ b/2",
            "c_f,z = 0 (z_g > b/2), 0.6 (z_g ≤ b/2)",
            "F_w = c_f q_p π b²/4, z_e = z_g + b/2",
        ),
        assumptions=(
            "The structural factor c_s c_d is 1.",
            "Levels between the three roughness lines are interpolated on log k/b; a gap of exactly b/2 counts as near "
            "the ground.",
        ),
        limitations=(
            "The ends of the falling line (Re 3.8·10⁵ and 8.3·10⁵) were read from the figure.",
            "Legs, bracing, stairs and piping of a spherical tank are not included.",
        ),
        sources=(
            en1991_1_4(
                "7.10, expressions (7.22) to (7.24), Figure 7.30",
                "Levels 0.6, 0.4, 0.3 and 0.2 of Figure 7.30, factor 1.6 and c_f,z = 0.6 near the ground.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-3208", "mechanical/L-3005"),
        formula=_formula,
    )
)
