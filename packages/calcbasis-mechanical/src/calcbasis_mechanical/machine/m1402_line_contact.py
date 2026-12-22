"""mechanical/M-1402 — Hertz contact of two parallel cylinders, a cylinder on a plane and a cylinder in a groove."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._contact import ALLOWABLE_PRESSURE, HERTZ, MATERIAL, curvature, effective_modulus, positive, radius, rp1105

CALC_ID = "mechanical/M-1402"


def _formula(v, ctx):
    total = 1.0 / v["radius_1"] + curvature(CALC_ID, v, "radius_2")
    if total <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the groove is not larger than the cylinder, so they do not touch along one line.",
            hint="For a cylinder in a groove give radius_2 negative and larger in amount than radius_1.",
        )
    r, line_load = 1.0 / total, v["load"] / v["contact_length"]
    modulus = effective_modulus(v)
    b = math.sqrt(8.0 * line_load * r / (math.pi * modulus))
    pressure = 2.0 * line_load / (math.pi * b)
    out = {
        "max_pressure": pressure,
        "half_width": b,
        "mean_pressure": pressure * math.pi / 4.0,
        "line_load": line_load,
        "relative_radius": r,
        "effective_modulus": modulus,
    }
    if v["radius_2"] is not None and v["radius_2"] > 0.0:
        logs = math.log(4.0 * v["radius_1"] / b) + math.log(4.0 * v["radius_2"] / b)
        out["approach"] = 2.0 * line_load / (math.pi * modulus) * (2.0 / 3.0 + logs) * 1e3
    limit = v["allowable_pressure"]
    if limit is not None:
        out["load_capacity"] = v["load"] * (limit / pressure) ** 2
        if pressure > limit:
            ctx.warn("pressure_too_high", f"The pressure {pressure:.4g} MPa is above the allowable {limit:g} MPa.")
    if b > 0.1 * min(v["radius_1"], abs(v["radius_2"] or math.inf)):
        ctx.warn(
            "large_contact",
            "The half width is more than a tenth of a radius. The theory assumes a narrow contact; treat the result "
            "as an estimate.",
        )
    if v["contact_length"] < 4.0 * b:
        ctx.warn(
            "short_contact",
            "The contact is not much longer than wide, so it is no line contact; see mechanical/M-1403.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hertz line contact: cylinder on cylinder, plane or groove",
        version="1.0.0",
        summary=(
            "Half width, largest and mean pressure of a cylinder pressed on a parallel cylinder, on a plane or into a "
            "groove, the approach of two cylinders, and the load that an allowable pressure permits."
        ),
        keywords=(
            "Hertz contact",
            "Hertzian stress",
            "line contact",
            "roller contact",
            "cylinder on plate",
            "contact pressure",
            "contact stress",
            "赫兹接触",
            "线接触",
            "接触应力",
            "圆柱接触",
            "滚子接触",
            "接触半宽",
        ),
        inputs=(
            positive("load", "Force that presses the bodies together.", "N", "F"),
            positive("contact_length", "Length of the line of contact.", "mm", "l"),
            positive("radius_1", "Radius of the cylinder (body 1).", "mm", "R_1"),
            radius("radius_2", "Radius of body 2.", "R_2"),
            *MATERIAL,
            ALLOWABLE_PRESSURE,
        ),
        outputs=(
            Output("max_pressure", "Largest contact pressure, in the middle of the strip.", "MPa", "p_0"),
            Output("half_width", "Half width of the contact strip.", "mm", "b"),
            Output("mean_pressure", "Mean contact pressure.", "MPa", "p_m"),
            Output("approach", "Distance by which the axes of two cylinders move together.", "um", "δ"),
            Output("load_capacity", "Load at which the allowable pressure is reached.", "N", "F_lim"),
            Output("line_load", "Load per length.", "N/mm", "w", intermediate=True),
            Output("relative_radius", "Relative radius of curvature.", "mm", "R", intermediate=True),
            Output("effective_modulus", "Effective modulus of the pair.", "MPa", "E'", intermediate=True),
        ),
        formulas=(
            "w = F/l, 1/R = 1/R_1 + 1/R_2",
            "E' = 2/[(1 − ν_1²)/E_1 + (1 − ν_2²)/E_2]",
            "b = √[8·w·R/(π·E')]",
            "p_0 = 2·w/(π·b), p_m = w/(2·b)",
            "δ = 2·w/(π·E')·[2/3 + ln(4·R_1/b) + ln(4·R_2/b)]",
            "F_lim = F·(p_lim/p_0)²",
        ),
        assumptions=(
            "Smooth, elastic, isotropic bodies without friction; the axes are parallel and the load is spread evenly "
            "over the length.",
        ),
        limitations=(
            "Higher pressure at the ends of the line, tilting and crowning are not covered.",
            "The approach is returned for two cylinders only; for a plane or a groove it depends on the shape of the "
            "whole body.",
            "Yielding below the surface is not checked; see mechanical/M-1404.",
            "Allowable pressures have to come from a standard, a catalogue or tests.",
        ),
        sources=(HERTZ, rp1105("7.2, equation 44", "The approach is quoted there from ESDU (1978).")),
        related=("mechanical/M-1401", "mechanical/M-1403", "mechanical/M-1404", "mechanical/M-1413"),
        formula=_formula,
    )
)
