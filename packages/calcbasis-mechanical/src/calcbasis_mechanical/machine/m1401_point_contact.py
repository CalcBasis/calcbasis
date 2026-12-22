"""mechanical/M-1401 — Hertz contact of two balls, a ball on a plane and a ball in a spherical seat."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._contact import ALLOWABLE_PRESSURE, HERTZ, MATERIAL, curvature, effective_modulus, positive, radius, rp1105

CALC_ID = "mechanical/M-1401"


def _formula(v, ctx):
    total = 1.0 / v["radius_1"] + curvature(CALC_ID, v, "radius_2")
    if total <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the seat is not larger than the ball, so they do not touch in one point.",
            hint="For a ball in a seat give radius_2 negative and larger in amount than radius_1.",
        )
    r, load = 1.0 / total, v["load"]
    modulus = effective_modulus(v)
    a = (1.5 * load * r / modulus) ** (1.0 / 3.0)
    pressure = 1.5 * load / (math.pi * a * a)
    approach = a * a / r
    weaker = min(v["poisson_ratio_1"], v["poisson_ratio_2"])
    out = {
        "max_pressure": pressure,
        "contact_radius": a,
        "approach": approach * 1e3,
        "mean_pressure": pressure / 1.5,
        "contact_stiffness": 1.5 * load / approach / 1e3,
        "edge_tension": (1.0 - 2.0 * weaker) * pressure / 3.0,
        "relative_radius": r,
        "effective_modulus": modulus,
    }
    limit = v["allowable_pressure"]
    if limit is not None:
        out["load_capacity"] = load * (limit / pressure) ** 3
        if pressure > limit:
            ctx.warn("pressure_too_high", f"The pressure {pressure:.4g} MPa is above the allowable {limit:g} MPa.")
    if a > 0.1 * min(v["radius_1"], abs(v["radius_2"] or math.inf)):
        ctx.warn(
            "large_contact",
            "The contact radius is more than a tenth of a ball or seat radius. The theory assumes a small contact; "
            "treat the result as an estimate.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hertz point contact: ball on ball, plane or seat",
        version="1.0.0",
        summary=(
            "Contact radius, largest and mean pressure, approach and stiffness of a ball pressed on another ball, on "
            "a plane or into a spherical seat, with the load that an allowable pressure permits."
        ),
        keywords=(
            "Hertz contact",
            "Hertzian stress",
            "point contact",
            "ball on plate",
            "sphere contact",
            "contact pressure",
            "contact stress",
            "赫兹接触",
            "点接触",
            "接触应力",
            "球与平面",
            "球面接触",
            "接触半径",
        ),
        inputs=(
            positive("load", "Force that presses the bodies together.", "N", "F"),
            positive("radius_1", "Radius of the ball (body 1).", "mm", "R_1"),
            radius("radius_2", "Radius of body 2.", "R_2"),
            *MATERIAL,
            ALLOWABLE_PRESSURE,
        ),
        outputs=(
            Output("max_pressure", "Largest contact pressure, in the middle of the contact.", "MPa", "p_0"),
            Output("contact_radius", "Radius of the contact circle.", "mm", "a"),
            Output("approach", "Distance by which the bodies move together.", "um", "δ"),
            Output("mean_pressure", "Mean contact pressure.", "MPa", "p_m"),
            Output("contact_stiffness", "Stiffness of the contact at this load, dF/dδ.", "kN/mm", "k"),
            Output("edge_tension", "Largest tensile stress, at the edge of the contact.", "MPa", "σ_t"),
            Output("load_capacity", "Load at which the allowable pressure is reached.", "N", "F_lim"),
            Output("relative_radius", "Relative radius of curvature.", "mm", "R", intermediate=True),
            Output("effective_modulus", "Effective modulus of the pair.", "MPa", "E'", intermediate=True),
        ),
        formulas=(
            "1/R = 1/R_1 + 1/R_2",
            "E' = 2/[(1 − ν_1²)/E_1 + (1 − ν_2²)/E_2]",
            "a = [3·F·R/(2·E')]^(1/3)",
            "p_0 = 3·F/(2·π·a²), p_m = F/(π·a²)",
            "δ = a²/R, k = 3·F/(2·δ)",
            "σ_t = (1 − 2·ν)·p_0/3",
            "F_lim = F·(p_lim/p_0)³",
        ),
        assumptions=(
            "Smooth, elastic, isotropic bodies without friction; the contact is small against both radii.",
            "The tensile stress at the edge takes the smaller of the two Poisson's ratios.",
        ),
        limitations=(
            "Yielding below the surface is not checked; see mechanical/M-1404. The pressure is not a stress to "
            "compare with the yield strength.",
            "The approach covers the contact zone only, not the bending or compression of the parts behind it.",
            "Allowable pressures have to come from a standard, a catalogue or tests.",
        ),
        sources=(HERTZ, rp1105("7.1, equations 40 to 43", "Written there for the general ellipse.")),
        related=("mechanical/M-1402", "mechanical/M-1403", "mechanical/M-1404", "mechanical/M-1414"),
        formula=_formula,
    )
)
