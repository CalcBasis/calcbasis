"""mechanical/F-3202 — buckling of a hydraulic cylinder rod (Euler and J. B. Johnson)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._oil import positive

CALC_ID = "mechanical/F-3202"

LENGTH_FACTORS = {"fixed_free": 2.0, "pinned_pinned": 1.0, "fixed_pinned": math.sqrt(0.5), "fixed_fixed": 0.5}
"""Buckling length over real length; 2, 1 and 1/√2 are the end conditions C = 1/4, 1 and 2 of the Danfoss catalogue."""

DANFOSS = Source(
    title="Hydraulic cylinder catalogue BC458059250641: buckling of the piston rod",
    publisher="Danfoss",
    license_status="method_cited",
    section="Page 33: Euler and J. B. Johnson formulas, safety factor 3.5, table of allowable lengths",
    url="https://assets.danfoss.com/documents/latest/283498/BC458059250641en-000101.pdf",
    note="Read for the method, the end conditions C = 2, 1 and 0.25 and the safety factor. The printed lengths of the "
    "100 mm bore follow from E = 30·10⁶ psi and a yield strength of 45 ksi, values found here from the table itself.",
)
NARVYDAS = Source(
    title="Buckling strength of hydraulic cylinders: an engineering approach and finite element analysis, Mechanika "
    "22(6), 474-477 (2016)",
    publisher="Kaunas University of Technology (E. Narvydas)",
    license_status="method_cited",
    url="https://epubl.ktu.edu/object/elaba:20079820/20079820.pdf",
    note="Read for the usual practice: Euler for slender rods, another curve for stocky ones, the safety factor 3.5 "
    "of Bosch Rexroth, and the comparison with finite elements.",
)


def _formula(v, ctx):
    d, length, load = v["rod_diameter"], v["length"], v["load"]
    e, fy, need = v["elastic_modulus"], v["yield_strength"], v["required_safety_factor"]
    k = LENGTH_FACTORS[v["end_condition"]]
    area = math.pi * d**2 / 4.0
    slenderness = 4.0 * k * length / d
    limit = math.pi * math.sqrt(2.0 * e / fy)

    if slenderness >= limit:
        stress = math.pi**2 * e / slenderness**2
    else:
        stress = fy * (1.0 - fy * slenderness**2 / (4.0 * math.pi**2 * e))
    critical = stress * area / 1000.0
    safety = critical / load

    wanted = need * load * 1000.0 / area
    if wanted > fy:
        allowable_length = 0.0
    elif wanted > fy / 2.0:
        allowable_length = 2.0 * math.pi / fy * math.sqrt(e * (fy - wanted)) * d / (4.0 * k)
    else:
        allowable_length = math.pi * math.sqrt(e / wanted) * d / (4.0 * k)
    if safety < need:
        ctx.warn(
            "buckling_safety_low",
            f"The safety factor against buckling is {safety:.2f}, below the required {need:g}. Use a thicker rod, a "
            f"shorter extended length (at most {allowable_length:.0f} mm for this load) or a stiffer mounting.",
        )
    return {
        "critical_load": critical,
        "allowable_load": critical / need,
        "safety_factor": safety,
        "allowable_length": allowable_length,
        "slenderness": slenderness,
        "slenderness_limit": limit,
        "critical_stress": stress,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Buckling of a hydraulic cylinder piston rod",
        version="1.0.0",
        summary=(
            "Critical load, safety factor and longest allowable length of an extended cylinder in thrust, with the "
            "whole length taken at the stiffness of the rod. Euler's formula is used for slender rods and the J. B. "
            "Johnson parabola for stocky ones, as cylinder catalogues do, with a safety factor of 3.5 unless "
            "another is given."
        ),
        keywords=(
            "buckling",
            "rod buckling",
            "piston rod",
            "Euler",
            "Johnson parabola",
            "column",
            "maximum stroke",
            "allowable length",
            "活塞杆屈曲",
            "压杆稳定",
            "活塞杆稳定性",
            "失稳",
            "最大行程",
            "液压缸",
        ),
        inputs=(
            positive("rod_diameter", "Diameter of the solid piston rod.", "mm", "d"),
            positive(
                "length",
                "Length between the mountings with the rod fully extended: cylinder, stroke and rod end together.",
                "mm",
                "L",
            ),
            positive("load", "Largest pushing force.", "kN", "F"),
            Param(
                "end_condition",
                "fixed_free: cylinder clamped, load not guided. pinned_pinned: pivots at both ends. fixed_pinned: "
                "cylinder clamped, load pivoted and guided. fixed_fixed: clamped, load rigidly guided.",
                kind="choice",
                choices=tuple(LENGTH_FACTORS),
            ),
            positive(
                "yield_strength", "Yield strength of the rod steel, from its certificate or standard.", "MPa", "R_e"
            ),
            positive(
                "elastic_modulus",
                "Elastic modulus of the rod.",
                "MPa",
                "E",
                required=False,
                default=210000.0,
                default_reason="steel, the value the catalogue gives",
            ),
            Param(
                "required_safety_factor",
                "Safety factor wanted against buckling.",
                symbol="S_req",
                required=False,
                default=3.5,
                default_reason="usual in cylinder catalogues (Danfoss, Bosch Rexroth)",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("critical_load", "Buckling load.", "kN", "F_cr"),
            Output("allowable_load", "Buckling load over the required safety factor.", "kN", "F_all"),
            Output("safety_factor", "Safety factor at the given load.", "1", "S"),
            Output("allowable_length", "Longest length for the given load and safety factor.", "mm", "L_max"),
            Output("slenderness", "Slenderness of the rod.", "1", "λ", True),
            Output("slenderness_limit", "Slenderness above which Euler's formula holds.", "1", "λ_c", True),
            Output("critical_stress", "Mean stress in the rod at the buckling load.", "MPa", "σ_cr", True),
        ),
        formulas=(
            "λ = 4·k·L/d, λ_c = π·√(2·E/R_e)",
            "σ_cr = π²·E/λ² for λ ≥ λ_c",
            "σ_cr = R_e·(1 − R_e·λ²/(4·π²·E)) for λ < λ_c",
            "F_cr = σ_cr·π·d²/4",
            "F_all = F_cr/S_req, S = F_cr/F",
            "L_max = L at which S = S_req",
        ),
        assumptions=(
            "Straight solid rod with a central load; the stiffer cylinder tube is counted as rod, which is on the "
            "safe side.",
            "k is 2 (fixed_free), 1 (pinned_pinned), 1/√2 (fixed_pinned) or 0.5 (fixed_fixed).",
        ),
        limitations=(
            "The weight of a level cylinder, side loads, play in the guides and friction in the pivots bend the rod "
            "and are not included.",
            "The stepped-column method of ISO/TS 13725 is not used.",
        ),
        sources=(DANFOSS, NARVYDAS),
        related=("mechanical/F-3002", "mechanical/F-3001"),
        formula=_formula,
    )
)
