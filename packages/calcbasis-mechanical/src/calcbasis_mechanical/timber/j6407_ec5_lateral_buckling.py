"""mechanical/J-6407 — lateral buckling of a timber beam (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import DEPTH, E_05, EC5_SCOPE, F_MD, WIDTH, en1995, scope_error, torsion_inertia

CALC_ID = "mechanical/J-6407"


_LENGTH = {  # Table 6.1
    "simple_moment": 1.0,
    "simple_uniform": 0.9,
    "simple_point": 0.8,
    "cantilever_uniform": 0.5,
    "cantilever_point": 0.8,
}
_LEVEL = {"compression_edge": 2.0, "centre": 0.0, "tension_edge": -0.5}


def _formula(v, ctx):
    width, depth, modulus = v["width"], v["depth"], v["modulus_5"]
    length = 1000.0 * _LENGTH[v["loading"]] * v["span"]
    if v["loading"] != "simple_moment":
        length += _LEVEL[v["load_level"]] * depth
    if length <= 0.0:
        raise scope_error(CALC_ID, "the beam is too short for its depth.", "Check span and depth.")
    if v["shear_modulus_5"] is None:
        critical = 0.78 * width**2 * modulus / (depth * length)
    else:
        long, short = max(width, depth), min(width, depth)
        torsion = torsion_inertia(long / short) * long * short**3
        root = math.sqrt(modulus * depth * width**3 / 12.0 * v["shear_modulus_5"] * torsion)
        critical = math.pi * root / (length * width * depth**2 / 6.0)
    relative = math.sqrt(v["bending_strength_k"] / critical)
    factor = 1.0 if relative <= 0.75 else 1.56 - 0.75 * relative if relative <= 1.4 else 1.0 / relative**2
    stress = 6e6 * v["moment"] / (width * depth**2)
    bending = stress / (factor * v["bending_strength"])
    use = bending if v["axial_ratio"] == 0.0 else max(bending, bending**2 + v["axial_ratio"])
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The beam can buckle sideways under this load.")
    return {
        "utilization": use,
        "buckling_factor": factor,
        "relative_slenderness": relative,
        "critical_stress": critical,
        "effective_length": length / 1000.0,
        "bending_stress": stress,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Lateral buckling of a timber beam (Eurocode 5)",
        version="1.0.1",
        summary="Critical bending stress and factor k_crit of a slender rectangular timber beam, with a compressive force if there is one.",
        keywords=(
            "lateral torsional buckling",
            "kcrit",
            "critical bending stress",
            "effective length",
            "glulam beam",
            "侧扭屈曲",
            "侧向稳定",
            "临界弯曲应力",
            "Eurocode 5",
            "EN 1995",
            "timber",
            "wood",
            "欧标木结构",
        ),
        inputs=(
            Param(
                "moment",
                "Design moment about the strong axis.",
                unit="kN*m",
                symbol="M_y",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            WIDTH,
            DEPTH,
            Param(
                "span",
                "Span between points where the beam cannot tip or move sideways.",
                unit="m",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "loading",
                "Beam and load. simple_moment, simple_uniform, simple_point (at mid-span): on two supports. cantilever_uniform, cantilever_point (at the tip).",
                kind="choice",
                choices=("simple_moment", "simple_uniform", "simple_point", "cantilever_uniform", "cantilever_point"),
            ),
            Param(
                "load_level",
                "Where the load sits: compression_edge (on top of a simple beam), centre or tension_edge.",
                kind="choice",
                choices=("compression_edge", "centre", "tension_edge"),
                required=False,
                default="compression_edge",
                default_reason="the load rests on the beam",
            ),
            F_MD,
            Param(
                "bending_strength_k",
                "Characteristic bending strength.",
                unit="MPa",
                symbol="f_m,k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            E_05,
            Param(
                "shear_modulus_5",
                "Shear modulus, 5 % value. With it the general formula is used; without it the short one for softwood.",
                unit="MPa",
                symbol="G_0,05",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "axial_ratio",
                "Utilization by the compressive force alone for the weak axis, σ_c,0,d/(k_c,z·f_c,0,d), from mechanical/J-6406.",
                symbol="U_c",
                required=False,
                default=0.0,
                default_reason="no compressive force",
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. The member is safe up to 1.", "1", "U"),
            Output("buckling_factor", "Factor k_crit.", "1", "k_crit"),
            Output("relative_slenderness", "Relative slenderness for bending.", "1", "λ_rel,m"),
            Output("critical_stress", "Critical bending stress.", "MPa", "σ_m,crit"),
            Output("effective_length", "Effective length.", "m", "l_ef"),
            Output("bending_stress", "Bending stress.", "MPa", "σ_m,d"),
        ),
        formulas=(
            "σ_m,d ≤ k_crit·f_m,y,d, λ_rel,m = √(f_m,k/σ_m,crit)",
            "softwood: σ_m,crit = 0.78·b²·E_0,05/(h·l_ef)",
            "general: σ_m,crit = π·√(E_0,05·I_z·G_0,05·I_tor)/(l_ef·W_y)",
            "k_crit = 1 (λ_rel,m ≤ 0.75), 1.56 - 0.75·λ_rel,m (≤ 1.4), 1/λ_rel,m² (above)",
            "l_ef = r·l + 2·h (load on the compression edge), - 0.5·h (tension edge); r from Table 6.1",
            "with compression: U = max(σ_m,d/(k_crit·f_m,y,d), (σ_m,d/(k_crit·f_m,y,d))² + U_c) ≤ 1",
        ),
        assumptions=(
            "The supports hold the beam against tipping.",
            "The beam is straight within the limits of section 10 of the code.",
            "A constant moment has no load level.",
        ),
        limitations=(
            EC5_SCOPE,
            "A beam whose compression edge is held over its whole length and which cannot tip at the supports has k_crit = 1 and does not need this check.",
            "The short formula is for softwood of full rectangular section only.",
            "With a compressive force use mechanical/J-6406 as well.",
        ),
        sources=(en1995("6.3.3, Table 6.1", "Equations 6.30 to 6.35."),),
        related=(
            "mechanical/J-6403",
            "mechanical/J-6406",
            "mechanical/J-5101",
        ),
        formula=_formula,
    )
)
