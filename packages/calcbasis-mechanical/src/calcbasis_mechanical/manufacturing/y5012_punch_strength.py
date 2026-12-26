"""mechanical/Y-5012 — punch strength: smallest hole and longest punch."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import COLUMN, SJTU, ring_inertia

CALC_ID = "mechanical/Y-5012"


def _formula(v, ctx):
    d = v["diameter"]
    line = v["force_factor"] * v["thickness"] * v["shear_strength"]
    force = math.pi * d * line
    stress = 4.0 * line / d
    stiff = math.pi**2 * v["elastic_modulus"] * 1000.0 * ring_inertia(d, 0.0) / v["length_factor"] ** 2
    buckling = stiff / v["free_length"] ** 2
    out = {
        "force": force / 1000.0,
        "stress": stress,
        "stress_use": stress / v["allowed_stress"],
        "smallest_diameter": 4.0 * line / v["allowed_stress"],
        "buckling_force": buckling / 1000.0,
        "longest_length": math.sqrt(stiff / (v["buckling_safety"] * force)),
        "buckling_use": v["buckling_safety"] * force / buckling,
    }
    if out["stress_use"] > 1.0:
        ctx.warn("punch_crushed", "The hole is too small for this sheet: drill it, or use a stronger punch material.")
    if out["buckling_use"] > 1.0:
        ctx.warn("punch_buckles", "The punch is too long: guide its tip, step its shank or make it shorter.")
    if buckling / (math.pi * d**2 / 4.0) > v["allowed_stress"]:
        ctx.warn("not_slender", "The punch is short: it is crushed before it buckles, so the stress governs.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Punch strength: smallest hole and longest punch",
        version="1.0.0",
        summary="Compressive stress and buckling load of a round punch, the smallest hole that the punch material stands and the longest free length.",
        keywords=(
            "punch strength",
            "punch buckling",
            "smallest hole",
            "slender punch",
            "凸模强度",
            "凸模长度",
            "最小冲孔直径",
            "压杆稳定",
        ),
        inputs=(
            Param("diameter", "Diameter of the punch.", unit="mm", symbol="d", hard_min=0.0, hard_min_exclusive=True),
            Param("thickness", "Thickness of the sheet.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "shear_strength",
                "Shear strength of the sheet.",
                unit="MPa",
                symbol="τ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "force_factor",
                "Factor on the blanking force.",
                symbol="K",
                required=False,
                default=1.3,
                default_reason="usual allowance for blanking",
                hard_max=3.0,
                hard_min=1.0,
            ),
            Param(
                "allowed_stress",
                "Compressive stress allowed in the punch.",
                unit="MPa",
                symbol="σ_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "free_length",
                "Length of the punch at this diameter.",
                unit="mm",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus of the material.",
                unit="GPa",
                symbol="E",
                required=False,
                default=210.0,
                default_reason="tool steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length_factor",
                "Effective length over free length: 2 for a free tip, 0.7 for a tip guided in the stripper.",
                symbol="μ",
                hard_max=2.0,
                hard_min=0.5,
            ),
            Param("buckling_safety", "Safety factor against buckling.", symbol="S_k", hard_min=1.0),
        ),
        outputs=(
            Output("force", "Force on the punch.", "kN", "F"),
            Output("stress", "Compressive stress in the punch.", "MPa", "σ"),
            Output("stress_use", "Stress over the allowed one.", "1", "u_σ"),
            Output("smallest_diameter", "Smallest diameter for the allowed stress.", "mm", "d_1"),
            Output("buckling_force", "Buckling load of the punch.", "kN", "F_k"),
            Output("longest_length", "Longest free length with the safety factor.", "mm", "l_1"),
            Output("buckling_use", "Force times safety factor over the buckling load.", "1", "u_k"),
        ),
        formulas=(
            "F = K·π·d·t·τ, σ = 4·K·t·τ/d",
            "d_1 = 4·K·t·τ/σ_c",
            "F_k = π³·E·d⁴/(64·(μ·l)²)",
            "l_1 = π/μ·√(E·π·d⁴/(64·S_k·F))",
        ),
        assumptions=(
            "The punch is a round bar of one diameter, loaded in its axis.",
            "The force is spread evenly over the section.",
        ),
        limitations=(
            "Side forces from a dull edge or a strip that moves break slender punches earlier.",
            "The edge is stressed more than the average; choose the allowed stress with that in mind.",
        ),
        sources=(
            COLUMN,
            SJTU,
        ),
        related=(
            "mechanical/Y-5001",
            "mechanical/Y-5005",
        ),
        formula=_formula,
    )
)
