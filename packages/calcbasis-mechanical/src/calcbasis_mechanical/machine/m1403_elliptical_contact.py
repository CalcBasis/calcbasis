"""mechanical/M-1403 — Hertz contact of two bodies with any principal radii."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._contact import (
    ALLOWABLE_PRESSURE,
    HERTZ,
    MATERIAL,
    curvature,
    effective_modulus,
    hertz_ellipse,
    positive,
    radius,
    rp1105,
)

CALC_ID = "mechanical/M-1403"


def _formula(v, ctx):
    first, second, third, fourth = (
        curvature(CALC_ID, v, name) for name in ("radius_1x", "radius_1y", "radius_2x", "radius_2y")
    )
    total = first + second + third + fourth
    d1, d2 = first - second, third - fourth
    twist = 2.0 * math.radians(v["axis_angle"])
    difference = math.sqrt(max(0.0, d1 * d1 + d2 * d2 + 2.0 * d1 * d2 * math.cos(twist)))
    large, small = 0.5 * (total + difference), 0.5 * (total - difference)
    if large <= 0.0 or small <= 1e-6 * large:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the bodies do not touch in one point; the gap does not open in every direction.",
            hint="Check the signs of the radii (negative for hollow surfaces). For parallel cylinders use "
            "mechanical/M-1402.",
        )
    modulus = effective_modulus(v)
    load = v["load"]
    a, b, pressure, approach = hertz_ellipse(load, modulus, small, large)
    out = {
        "max_pressure": pressure,
        "semi_major_axis": a,
        "semi_minor_axis": b,
        "ellipse_ratio": a / b,
        "approach": approach * 1e3,
        "mean_pressure": pressure / 1.5,
        "contact_stiffness": 1.5 * load / approach / 1e3,
        "relative_radius_small": 1.0 / large,
        "relative_radius_large": 1.0 / small,
        "effective_modulus": modulus,
    }
    limit = v["allowable_pressure"]
    if limit is not None:
        out["load_capacity"] = load * (limit / pressure) ** 3
        if pressure > limit:
            ctx.warn("pressure_too_high", f"The pressure {pressure:.4g} MPa is above the allowable {limit:g} MPa.")
    if a > 0.5 / small or b > 0.1 / max(abs(c) for c in (first, second, third, fourth)):
        ctx.warn(
            "large_contact",
            "The contact ellipse is not small against the radii of the bodies. The theory assumes a small contact; "
            "treat the result as an estimate.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hertz elliptical contact: any principal radii",
        version="1.0.0",
        summary=(
            "Contact ellipse, largest and mean pressure, approach and stiffness of two bodies with any principal radii "
            "of curvature: crossed cylinders, a wheel on a rail, a ball in a groove or a crowned roller, with the load "
            "that an allowable pressure permits."
        ),
        keywords=(
            "Hertz contact",
            "elliptical contact",
            "crossed cylinders",
            "wheel rail contact",
            "ball in groove",
            "ball raceway contact",
            "crowned roller",
            "contact stress",
            "赫兹接触",
            "椭圆接触",
            "接触应力",
            "接触椭圆",
            "轮轨接触",
            "交叉圆柱",
            "球与滚道",
        ),
        inputs=(
            positive("load", "Force that presses the bodies together.", "N", "F"),
            radius("radius_1x", "First principal radius of body 1.", "r_1x"),
            radius("radius_1y", "Second principal radius of body 1, at right angles to the first.", "r_1y"),
            radius("radius_2x", "First principal radius of body 2.", "r_2x"),
            radius("radius_2y", "Second principal radius of body 2, at right angles to the first.", "r_2y"),
            Param(
                "axis_angle",
                "Angle between the plane of radius_1x and the plane of radius_2x.",
                unit="deg",
                symbol="ω",
                default=0.0,
                default_reason="both first radii lie in the same plane",
                hard_min=0.0,
                hard_max=90.0,
            ),
            *MATERIAL,
            ALLOWABLE_PRESSURE,
        ),
        outputs=(
            Output("max_pressure", "Largest contact pressure, in the middle of the contact.", "MPa", "p_0"),
            Output("semi_major_axis", "Longer half axis of the contact ellipse.", "mm", "a"),
            Output("semi_minor_axis", "Shorter half axis of the contact ellipse.", "mm", "b"),
            Output("ellipse_ratio", "Ratio of the axes.", "1", "κ"),
            Output("approach", "Distance by which the bodies move together.", "um", "δ"),
            Output("mean_pressure", "Mean contact pressure.", "MPa", "p_m"),
            Output("contact_stiffness", "Stiffness of the contact at this load, dF/dδ.", "kN/mm", "k"),
            Output("load_capacity", "Load at which the allowable pressure is reached.", "N", "F_lim"),
            Output("relative_radius_small", "Smaller relative radius of the gap.", "mm", "R_b", intermediate=True),
            Output("relative_radius_large", "Larger relative radius of the gap.", "mm", "R_a", intermediate=True),
            Output("effective_modulus", "Effective modulus of the pair.", "MPa", "E'", intermediate=True),
        ),
        formulas=(
            "Σ = 1/r_1x + 1/r_1y + 1/r_2x + 1/r_2y, D_1 = 1/r_1x − 1/r_1y, D_2 = 1/r_2x − 1/r_2y",
            "1/R_b, 1/R_a = [Σ ± √(D_1² + D_2² + 2·D_1·D_2·cos 2ω)]/2, 1/R = 1/R_a + 1/R_b",
            "R_a/R_b = [κ²·E(m) − K(m)]/[K(m) − E(m)], m = 1 − 1/κ²",
            "E' = 2/[(1 − ν_1²)/E_1 + (1 − ν_2²)/E_2]",
            "a = [6·κ²·E(m)·F·R/(π·E')]^(1/3), b = a/κ",
            "p_0 = 3·F/(2·π·a·b), p_m = F/(π·a·b)",
            "δ = K(m)·{9/[2·E(m)·R]·[F/(π·κ·E')]²}^(1/3), k = 3·F/(2·δ)",
            "F_lim = F·(p_lim/p_0)³",
        ),
        assumptions=(
            "Smooth, elastic, isotropic bodies without friction; the contact is small against the radii.",
            "K(m) and E(m) are the complete elliptic integrals of the first and second kind.",
        ),
        limitations=(
            "An ellipse that reaches over the edge of a groove or a roller is not covered.",
            "Yielding below the surface is not checked; see mechanical/M-1404 for circular and line contacts.",
            "Allowable pressures have to come from a standard, a catalogue or tests.",
        ),
        sources=(
            HERTZ,
            rp1105(
                "7.1, equations 37 to 43 and table 11",
                "The report gives curve fits for κ and the elliptic integrals that its table 11 shows to be within 4 % "
                "of the numerical values for curvature ratios from 1 to 100; the exact values are used here.",
            ),
        ),
        related=("mechanical/M-1401", "mechanical/M-1402", "mechanical/M-1414"),
        formula=_formula,
    )
)
