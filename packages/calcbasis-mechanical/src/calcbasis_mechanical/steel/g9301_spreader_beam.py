"""mechanical/G-9301 — lifting beam and spreader beam: forces and strength with a design factor."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g2101_aisc_flexural_buckling import AISC_E3, critical_stress

CALC_ID = "mechanical/G-9301"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
GRAVITY = 9.80665

STATICS = Source(
    title="Lifting beam and spreader beam as simple beams, statics",
    license_status="own_derivation",
    note="The spreader is a beam-column between its two slings. Bending is amplified with the elastic buckling stress. "
    "For lateral buckling the column curve is used with the elastic lateral buckling stress, which is on the safe side.",
)
FACTORS = Source(
    title="C. Rajendra, Design and evaluation of overhead lifting lugs, PDH Online course S106",
    publisher="PDH Online",
    url="https://www.pdhonline.com/courses/s106/s106.pdf",
    license_status="method_cited",
    note="Read on 2026-12-22. It quotes ANSI N14.6 with a factor of 3 on yield and 5 on ultimate strength. ASME BTH-1 "
    "was not read, so its factors are not given here and the design factor is an input.",
)


def _formula(v, ctx):
    length, load = v["length"], v["load"] * v["dynamic_factor"]
    own = v["self_mass_per_length"] * GRAVITY * v["dynamic_factor"] / 1e3  # kN/m
    spreader = v["arrangement"] == "spreader"
    area, modulus, fy, factor = v["area"], v["section_modulus"], v["yield_strength"], v["design_factor"]
    end = load / 2.0 + own * length / 2e3
    middle = own * (length / 1e3) ** 2 / 8.0
    fe, fcr, _ = critical_stress(fy, v["elastic_modulus"], length / v["radius_of_gyration_min"])
    if spreader:
        if v["sling_angle"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a spreader needs sling_angle.",
                hint="Enter the angle between the top slings and the horizontal, usually 45 to 60 degrees.",
            )
        angle = math.radians(v["sling_angle"])
        sling, axial = end / math.sin(angle), end / math.tan(angle)
        if v["sling_angle"] < 45.0:
            ctx.warn("flat_sling", "Slings flatter than 45° put a large compression into the spreader.")
        moment = middle + axial * v["sling_offset"] / 1e3
        hook = 2.0 * end
    else:
        sling, axial = 0.0, 0.0
        moment = load * length / 4e3 + middle
        hook = load + own * length / 1e3
    compression, bending = axial * 1e3 / area, moment * 1e6 / modulus
    allow_c = fcr / factor
    allow_b = fy / factor
    if v["critical_moment"] is not None:
        lateral = v["critical_moment"] * 1e6 / modulus
        allow_b = (0.658 ** (fy / lateral) * fy if fy / lateral <= 2.25 else 0.877 * lateral) / factor
    else:
        ctx.warn("lateral_buckling_not_checked", "No critical moment: lateral-torsional buckling is not checked.")
    ratio = factor * compression / fe
    if ratio >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the compression times the design factor is above the elastic buckling load.",
            hint="Use a stiffer section, a shorter spreader or steeper slings.",
        )
    use = compression / allow_c + bending / allow_b / (1.0 - ratio)
    if use > 1.0:
        ctx.warn("strength_exceeded", "The beam does not reach the design factor. Use a larger section.")
    return {
        "utilization": use,
        "moment": moment,
        "axial_force": axial,
        "top_sling_force": sling,
        "hook_load": hook,
        "compression_stress": compression,
        "bending_stress": bending,
        "allowable_compression": allow_c,
        "allowable_bending": allow_b,
        "slenderness": length / v["radius_of_gyration_min"],
        "elastic_buckling_stress": fe,
    }


def _p(name, text, unit, symbol, **extra):
    return Param(name, text, unit=unit, symbol=symbol, **{**_POS, **extra})


register(
    Calculation(
        id=CALC_ID,
        name="Lifting beam and spreader beam: sling force, compression, bending and strength",
        version="1.1.0",
        summary=(
            "Forces in a lifting beam (one hook in the middle) or a spreader beam (two slings to the hook) with the load "
            "at the ends, and the check of compression and bending with a design factor on the strength."
        ),
        keywords=(
            "spreader beam design",
            "lifting beam design",
            "below the hook lifting beam",
            "spreader bar compression sling angle",
            "lifting beam bending stress design factor",
            "rigging beam strength",
            "吊梁 设计",
            "平衡梁 撑杆 吊具 受压 受弯",
            "吊装 扁担梁 强度",
        ),
        inputs=(
            Param(
                "arrangement",
                "lifting_beam: hung from one point in the middle, works in bending. spreader: hung from its ends by two "
                "slings, works in compression.",
                kind="choice",
                choices=("lifting_beam", "spreader"),
            ),
            _p("load", "Lifted load, half at each end.", "kN", "W"),
            _p("length", "Distance between the two load points.", "mm", "L"),
            Param(
                "sling_angle",
                "Angle between the top slings and the horizontal, for a spreader.",
                unit="deg",
                symbol="θ",
                required=False,
                hard_min=20.0,
                hard_max=85.0,
            ),
            Param(
                "sling_offset",
                "Height of the top sling connection above or below the beam axis, for a spreader.",
                unit="mm",
                symbol="e",
                default=0.0,
                default_reason="Slings that meet the load line on the beam axis.",
                hard_min=0.0,
            ),
            _p("area", "Cross-section area of the beam.", "mm^2", "A"),
            _p("section_modulus", "Section modulus for vertical bending.", "mm^3", "S_x"),
            _p("radius_of_gyration_min", "Smallest radius of gyration.", "mm", "r"),
            _p("yield_strength", "Yield strength of the beam.", "MPa", "F_y", hard_min=150.0, hard_max=960.0),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=199947.96,
                default_reason="29,000 ksi, the value of AISC 360.",
                hard_min=150000.0,
                hard_max=250000.0,
            ),
            Param(
                "critical_moment",
                "Elastic lateral-torsional buckling moment of the beam.",
                unit="kN*m",
                symbol="M_cr",
                required=False,
                **_POS,
            ),
            Param(
                "self_mass_per_length",
                "Mass of the beam per length.",
                unit="kg/m",
                symbol="g",
                default=0.0,
                default_reason="Own weight left out.",
                hard_min=0.0,
            ),
            Param(
                "design_factor",
                "Factor on yield and buckling, from the rule for your lifting device. ANSI N14.6 asks for 3 on yield.",
                symbol="N_d",
                hard_min=1.5,
                hard_max=10.0,
            ),
            Param(
                "dynamic_factor",
                "Factor on load and own weight for hoisting, if the design factor does not include it.",
                symbol="φ",
                default=1.0,
                default_reason="Impact is part of the design factor.",
                hard_min=1.0,
                hard_max=3.0,
            ),
        ),
        outputs=(
            Output("utilization", "Interaction of compression and bending; at most 1.", "1", "U"),
            Output("moment", "Largest bending moment.", "kN*m", "M"),
            Output("axial_force", "Compression in the spreader.", "kN", "C"),
            Output("top_sling_force", "Tension in each top sling of a spreader.", "kN", "T"),
            Output("hook_load", "Load on the hook with the beam.", "kN", "H"),
            Output("compression_stress", "Compression stress.", "MPa", "f_a"),
            Output("bending_stress", "Bending stress.", "MPa", "f_b"),
            Output("allowable_compression", "Allowable compression stress.", "MPa", "F_a", intermediate=True),
            Output("allowable_bending", "Allowable bending stress.", "MPa", "F_b", intermediate=True),
            Output("slenderness", "Slenderness ratio.", "1", "L/r", intermediate=True),
            Output("elastic_buckling_stress", "Elastic buckling stress.", "MPa", "F_e", intermediate=True),
        ),
        formulas=(
            "V = φ·(W/2 + g·L/2)",
            "spreader: T = V/sin θ, C = V/tan θ, M = C·e + φ·g·L²/8",
            "lifting beam: C = 0, M = φ·(W·L/4 + g·L²/8)",
            "f_a = C/A, f_b = M/S_x",
            "F_a = F_cr(F_y, F_e)/N_d, F_b = F_cr(F_y, M_cr/S_x)/N_d",
            "F_cr(F_y, F) = 0.658^(F_y/F)·F_y for F_y/F ≤ 2.25, else 0.877·F",
            "U = f_a/F_a + f_b/(F_b·(1 − N_d·f_a/F_e))",
        ),
        assumptions=(
            "The load hangs at both ends and the hook is above the middle. g is a weight per length in the formulas.",
            "V is the vertical force at each end. F_e = π²·E/(L/r)² with E = 29,000 ksi unless you enter another value.",
            "Without M_cr, F_b = F_y/N_d.",
            "C·e is added to the bending of the own weight, whatever its sign.",
        ),
        limitations=(
            "Lugs, pins, welds, web crippling and shear are not checked.",
            "ASME BTH-1 has its own formulas and factors. This is not a check to BTH-1.",
            "A lifting beam with one hook can tilt. See mechanical/G-9308 for stability.",
        ),
        sources=(STATICS, AISC_E3, FACTORS),
        related=("mechanical/G-9306", "mechanical/G-9307", "mechanical/G-9308", "mechanical/B-705"),
        formula=_formula,
    )
)
