"""mechanical/C-6310 — Micropile in very weak soil or through a void: buckling (FHWA)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._gb import fhwa_micropiles, not_negative, positive, zero

CALC_ID = "mechanical/C-6310"
SCOPE = "Follows FHWA NHI-05-039 (2005), allowable stress design."


def _formula(v, ctx):
    outer, wall, e, fy = v["casing_diameter"], v["wall_thickness"], v["steel_modulus"], v["yield_strength"]  # mm, MPa
    if 2.0 * wall >= outer:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wall fills the whole casing.",
            hint="wall_thickness must be less than half of casing_diameter. Take the loss by corrosion off the wall.",
        )
    inner = outer - 2.0 * wall
    area = math.pi * (outer**2 - inner**2) / 4.0
    inertia = math.pi * (outer**4 - inner**4) / 64.0
    bar = v["bar_area"]
    grout = math.pi * inner**2 / 4.0 - bar
    if grout < 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the bar does not fit into the casing.", hint="bar_area is in mm²."
        )
    length, soil = v["weak_length"], v["soil_modulus"]
    limit = 1.0 / (4.0 * inertia / area**2 * e / fy**2)
    gyration = math.sqrt(inertia / area)
    slender = v["length_factor"] * length * 1000.0 / gyration
    border = math.sqrt(2.0 * math.pi**2 * e / fy)
    safety = v["safety_factor"]
    allowed = (
        fy / safety * (1.0 - slender**2 / (2.0 * border**2))
        if slender <= border
        else math.pi**2 * e / (safety * slender**2)
    )
    full = (0.4 * v["grout_strength"] * grout + 0.47 * fy * (bar + area)) / 1000.0
    risk = soil < limit * (1.0 - 1e-12)
    # a value of 1/2.12 is a little more than 0.47: the reduction never raises the load
    factor = min(allowed / (0.47 * fy), 1.0) if risk else 1.0
    critical = (
        math.pi**2 * e * inertia / (length * 1000.0) ** 2 + soil / 1000.0 * (length * 1000.0) ** 2 / math.pi**2
    ) / 1000.0  # N to kN
    result = {
        "soil_modulus_limit": 1000.0 * limit,
        "allowable_load": factor * full,
        "unreduced_load": full,
        "reduction": factor,
        "critical_load": critical,
        "slenderness": slender,
        "slenderness_border": border,
        "allowable_stress": allowed,
        "steel_area": area,
        "second_moment": inertia / 1e4,
    }
    if risk:
        ctx.warn(
            "can_buckle",
            f"The soil modulus is below {1000 * limit:.4g} kPa, so the pile can buckle before the steel yields. The allowable load is reduced as for a column without soil.",
        )
    load = v["load"]
    if load is not None:
        result["utilization"] = 100.0 * load / result["allowable_load"]
        if result["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is {result['utilization']:.4g} % of the allowable load.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Micropile in very weak soil or through a void: buckling (FHWA)",
        version="1.0.1",
        summary="Checks if a cased micropile can buckle in very weak or liquefied soil, in a scoured length or in a void, and gives the reduced allowable load, to FHWA NHI-05-039, 5.20.",
        keywords=(
            "细钢管桩压弯",
            "桩在软土里压弯",
            "thin steel pile buckle in soft ground",
            "micropile",
            "buckling",
            "cased micropile",
            "slender pile",
            "weak soil",
            "liquefaction",
            "scour",
            "karst void",
            "soil modulus",
            "allowable load",
            "微型桩",
            "压屈",
            "屈曲",
            "软弱土",
            "液化土层",
            "溶洞",
            "冲刷",
            "临界荷载",
            "FHWA",
        ),
        inputs=(
            positive("casing_diameter", "Outer diameter of the casing.", "mm", "d_o"),
            positive("wall_thickness", "Wall of the casing, less the loss by corrosion.", "mm", "t"),
            positive("yield_strength", "Yield strength of the steel, the smaller one of casing and bar.", "MPa", "F_y"),
            positive(
                "weak_length",
                "Length without good support: thickness of the weak soil, depth of scour or height of the void.",
                "m",
                "l",
            ),
            not_negative(
                "soil_modulus",
                "Lateral reaction modulus of the weak soil (Tables 5-12 and 5-13), 0 for a void or water.",
                "kPa",
                "E_s",
            ),
            positive("grout_strength", "Cylinder strength of the grout in the casing.", "MPa", "f'_c"),
            zero("bar_area", "Area of the bar in the casing.", "mm**2", "A_b", "casing without a bar"),
            positive(
                "steel_modulus",
                "Elastic modulus of the steel.",
                "MPa",
                "E",
                default=200000.0,
                default_reason="value given in the manual",
            ),
            positive(
                "length_factor",
                "Factor of the buckling length.",
                "1",
                "K",
                default=1.0,
                default_reason="pinned ends, as the manual assumes on the safe side",
            ),
            positive(
                "safety_factor",
                "Safety factor of the buckling stress.",
                "1",
                "FS",
                default=2.12,
                default_reason="value of the manual, from AASHTO 2002",
            ),
            positive("load", "Working load on the pile, for a check.", "kN", "P", False),
        ),
        outputs=(
            Output("allowable_load", "Allowable compression load of the cased length.", "kN", "P_a"),
            Output("utilization", "Load over the allowable load.", "percent", "η"),
            Output("soil_modulus_limit", "Soil modulus above which buckling does not govern.", "kPa", "E_lim"),
            Output("reduction", "Factor for buckling.", "1", "k_b"),
            Output("unreduced_load", "Allowable load without buckling.", "kN", "P_0"),
            Output("critical_load", "Elastic buckling load of the casing in the weak soil.", "kN", "P_cr"),
            Output("allowable_stress", "Allowable stress of the slender steel.", "MPa", "F_a"),
            Output("slenderness", "Length over the radius of gyration.", "1", "λ"),
            Output("slenderness_border", "Slenderness from which elastic buckling governs.", "1", "C_c"),
            Output("steel_area", "Area of the casing.", "mm**2", "A_c"),
            Output("second_moment", "Second moment of area of the casing.", "cm**4", "I"),
        ),
        formulas=(
            "E_lim = 1/((4·I/A_c²)·(E/F_y²))",
            "E_s ≥ E_lim: no reduction, k_b = 1",
            "E_s < E_lim: k_b = F_a/(0.47·F_y) ≤ 1",
            "λ = K·l/√(I/A_c), C_c = √(2·π²·E/F_y)",
            "λ ≤ C_c: F_a = F_y/FS·(1 − λ²/(2·C_c²)); λ > C_c: F_a = π²·E/(FS·λ²)",
            "P_0 = 0.4·f'_c·A_g + 0.47·F_y·(A_b + A_c), P_a = k_b·P_0",
            "P_cr = π²·E·I/l² + E_s·l²/π²",
        ),
        assumptions=(
            "Only the casing resists buckling; the grout and the bar add load capacity but no stiffness.",
            "The pile is loaded along its axis.",
        ),
        limitations=(
            SCOPE,
            "With bending in the same length use the interaction of axial load and bending as well (Eq. 5-3 of the manual).",
            "Threads of casing joints weaken the section; the manual asks for a check of them.",
            "The load in the ground is a separate check, see C-6308.",
            "P_cr with the given length is for information. Other wave lengths can give a smaller value; E_lim already covers the worst one.",
        ),
        sources=(fhwa_micropiles("5.20, Equations 5-28 to 5-32", "Limit of the soil modulus and allowable load."),),
        related=(
            "mechanical/C-6308",
            "mechanical/C-6601",
        ),
        formula=_formula,
    )
)
