"""mechanical/F-3204 — smallest piston rod against buckling."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._oil import positive
from .f3202_rod_buckling import DANFOSS, LENGTH_FACTORS, NARVYDAS

CALC_ID = "mechanical/F-3204"


def _formula(v, ctx):
    e, fy = v["elastic_modulus"], v["yield_strength"]
    wanted = 1000.0 * v["load"] * v["required_safety_factor"]
    effective = LENGTH_FACTORS[v["end_condition"]] * v["length"]
    limit = math.pi * math.sqrt(2.0 * e / fy)
    euler = (64.0 * wanted * effective**2 / (math.pi**3 * e)) ** 0.25
    johnson = math.sqrt(4.0 * wanted / (math.pi * fy) + 4.0 * fy * effective**2 / (math.pi**2 * e))
    diameter = euler if 4.0 * effective / euler >= limit else johnson
    out = {
        "required_rod_diameter": diameter,
        "strength_diameter": math.sqrt(4.0 * wanted / (math.pi * fy)),
        "buckling_length": effective,
        "slenderness": 4.0 * effective / diameter,
        "slenderness_limit": limit,
    }
    if v["chosen_rod_diameter"] is not None and v["chosen_rod_diameter"] < diameter * (1.0 - 1e-9):
        ctx.warn(
            "rod_too_thin",
            f"The chosen rod of {v['chosen_rod_diameter']:g} mm is thinner than the {diameter:.1f} mm needed.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Smallest piston rod diameter against buckling",
        version="1.0.0",
        summary=(
            "Rod diameter a pushing cylinder needs for its load, extended length and mounting so that it keeps the "
            "wanted safety against buckling: Euler for slender rods, the J. B. Johnson parabola for stocky ones. It "
            "is the reverse of mechanical/F-3202."
        ),
        keywords=(
            "rod diameter",
            "rod size",
            "piston rod buckling",
            "column",
            "Euler",
            "Johnson parabola",
            "extended length",
            "活塞杆直径",
            "活塞杆选径",
            "最小杆径",
            "压杆稳定",
            "失稳",
        ),
        inputs=(
            positive("load", "Largest pushing force.", "kN", "F"),
            positive(
                "length",
                "Length between the mountings with the rod fully extended: cylinder, stroke and rod end together.",
                "mm",
                "L",
            ),
            Param(
                "end_condition",
                "fixed_free: cylinder clamped, load not guided. pinned_pinned: pivots at both ends. fixed_pinned: "
                "cylinder clamped, load pivoted and guided. fixed_fixed: clamped, load rigidly guided.",
                kind="choice",
                choices=tuple(LENGTH_FACTORS),
            ),
            positive("yield_strength", "Yield strength of the rod steel.", "MPa", "R_e"),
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
            positive("chosen_rod_diameter", "Rod you choose, to check it.", "mm", "d_c", required=False),
        ),
        outputs=(
            Output("required_rod_diameter", "Smallest rod diameter against buckling.", "mm", "d"),
            Output("strength_diameter", "Diameter a very short rod would need.", "mm", "d_0"),
            Output("buckling_length", "Buckling length k·L.", "mm", "L_e"),
            Output("slenderness", "Slenderness of the rod found.", "1", "λ", True),
            Output("slenderness_limit", "Slenderness above which Euler's formula holds.", "1", "λ_c", True),
        ),
        formulas=(
            "L_e = k·L, λ = 4·L_e/d, λ_c = π·√(2·E/R_e)",
            "d = (64·S_req·F·L_e²/(π³·E))^(1/4) for λ ≥ λ_c",
            "d = √(d_0² + 4·R_e·L_e²/(π²·E)) for λ < λ_c",
            "d_0 = √(4·S_req·F/(π·R_e))",
        ),
        assumptions=(
            "Straight solid rod with a central load; the stiffer cylinder tube is counted as rod, which is on the "
            "safe side.",
            "k is 2 (fixed_free), 1 (pinned_pinned), 1/√2 (fixed_pinned) or 0.5 (fixed_fixed).",
        ),
        limitations=(
            "The weight of a level cylinder, side loads and play in the guides are not included.",
            "The stepped-column method of ISO/TS 13725 is not used.",
        ),
        sources=(DANFOSS, NARVYDAS),
        related=("mechanical/F-3202", "mechanical/F-3113", "mechanical/F-3006"),
        formula=_formula,
    )
)
