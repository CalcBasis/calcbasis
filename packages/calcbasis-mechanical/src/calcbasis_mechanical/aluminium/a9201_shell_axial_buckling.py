"""mechanical/A-9201 — axial buckling of aluminium cylinders (EN 1999-1-5)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, Param, register

from ._en1999 import CLASS, GAMMA_1, PROOF, YOUNG, choice, load, need, outside, passes, positive
from ._sheet_shell import SHELL_NOTE, TOLERANCE, en1999_5, imperfection, weld_factor

CALC_ID = "mechanical/A-9201"
LOAD = "axial"
LONG = {"bc1_bc1": 6.0, "bc1_bc2": 3.0, "bc2_bc2": 1.0}  # C_xb, table A.1


def _formula(v, ctx):
    radius, t, proof, length = v["radius"], v["thickness"], v["proof_strength"], v["length"]
    slim, omega = radius / t, length / sqrt(radius * t)
    if omega <= 1.7:
        factor = 1.36 - 1.83 / omega + 2.07 / omega**2
    elif omega < 0.5 * slim:
        factor = 1.0
    else:
        factor = max(0.6, 1.0 - 0.2 / LONG[v["ends"]] * (2.0 * omega / slim - 1.0))
    critical = 0.605 * YOUNG * factor / slim
    slender = sqrt(proof / critical)
    dent, chi = imperfection(LOAD, v["buckling_class"], v["tolerance_class"], slender, proof, v["clamped"] == "yes")
    if v["lap_joints"] == "yes":
        dent *= 0.70
    out = {
        "length_parameter": omega,
        "critical_stress": critical,
        "slenderness": slender,
        "check_limit": 0.03 * YOUNG / proof,
    }
    if v["internal_pressure"]:
        hoop = v["internal_pressure"] / 1.0e3 * slim
        if hoop >= proof / v["gamma_m1"]:
            raise outside(
                CALC_ID, "the internal pressure alone takes the whole strength of the wall.", "Use a thicker wall."
            )
        ratio = hoop / critical
        elastic = dent + (1.0 - dent) * ratio / (ratio + 0.3 / sqrt(dent))
        s = slim / 400.0
        plastic = (
            (1.0 - (ratio / slender**2) ** 2)
            * (1.0 - 1.0 / (1.12 + s**1.5))
            * (s**2 + 1.21 * slender**2)
            / (s * (s + 1.0))
        )
        out["elastic_pressure_factor"], out["plastic_pressure_factor"] = elastic, plastic
        dent = min(elastic, plastic)
    if slim <= out["check_limit"] and not v["internal_pressure"]:
        dent = chi = 1.0
    strength = dent * chi * proof / v["gamma_m1"]
    out["imperfection_factor"], out["buckling_factor"] = dent, chi
    if v["weld_haz_factor"] is not None:
        weld = weld_factor(
            CALC_ID,
            LOAD,
            v["buckling_class"],
            v["tolerance_class"],
            slender,
            need(v, "proof_haz_factor", "A weld"),
            v["weld_haz_factor"],
        )
        out["weld_factor"] = weld
        strength *= weld
    out["resistance"] = strength
    out["utilization"] = v["compression"] / strength
    passes(ctx, out["utilization"], "The shell")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Axial buckling of aluminium cylinders (EN 1999-1-5)",
        version="1.0.0",
        summary=(
            "Buckling resistance of a smooth aluminium cylinder under compression along its axis, with the "
            "effect of internal pressure, lap joints and welds, by Eurocode 9 part 1-5."
        ),
        keywords=(
            "aluminium cylindrical shell axial buckling",
            "aluminum silo tank wall meridional buckling",
            "EN 1999-1-5 annex A.1.2",
            "欧标 铝圆柱壳 轴压屈曲",
            "EN 1999-1-5 铝壳体 轴向受压",
        ),
        inputs=(
            positive("radius", "Radius of the middle of the wall.", "mm", "r"),
            positive("thickness", "Thickness of the wall.", "mm", "t"),
            positive("length", "Length of the cylinder between rings or ends that keep it round.", "mm", "l"),
            choice(
                "ends",
                (
                    "Support of the two ends: BC1 is held along the axis, BC2 is free to move along the axis. Both "
                    "are held round."
                ),
                "bc1_bc1",
                "bc1_bc2",
                "bc2_bc2",
                default="bc2_bc2",
                default_reason="The weakest case.",
            ),
            choice(
                "clamped",
                "yes if both ends are also held against turning.",
                "no",
                "yes",
                default="no",
                default_reason="Safe value; it matters for tolerance class 4 only.",
            ),
            PROOF,
            GAMMA_1,
            CLASS,
            TOLERANCE,
            load(
                "compression",
                "Design compression stress along the axis.",
                "MPa",
                "σ_x,Ed",
                default=0.0,
                default_reason="Resistance only.",
            ),
            load(
                "internal_pressure",
                "Internal pressure that is surely present together with the compression.",
                "kPa",
                "p",
                default=0.0,
                default_reason="No help from pressure.",
            ),
            choice(
                "lap_joints",
                "yes for a wall with lap joints along the axis direction of the stress.",
                "no",
                "yes",
                default="no",
                default_reason="Butt joints.",
            ),
            Param(
                "weld_haz_factor",
                (
                    "For welds across the stress: smaller of 1 and ρ_u,haz·f_u·γ_M1/(γ_M2·f_o), the strength of the "
                    "heat-affected zone. Leave it out for a shell without such welds."
                ),
                unit="1",
                symbol="ω_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
            ),
            Param(
                "proof_haz_factor",
                ("For welds across the stress: factor of the proof strength in the heat-affected zone (A-1203)."),
                unit="1",
                symbol="ρ_o,haz",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
            ),
        ),
        outputs=(
            Output("resistance", "Design resistance stress.", "MPa", "σ_x,Rd"),
            Output("utilization", "Stress over resistance; at most 1.", "1", "U"),
            Output("buckling_factor", "Buckling factor χ of the perfect shell.", "1", "χ_x"),
            Output("imperfection_factor", "Factor for dents.", "1", "α_x"),
            Output("critical_stress", "Elastic critical stress.", "MPa", "σ_x,cr"),
            Output("slenderness", "Slenderness of the shell.", "1", "λ_x", intermediate=True),
            Output("length_parameter", "Length parameter l/√(r·t).", "1", "ω", intermediate=True),
            Output("check_limit", "Up to this r/t no buckling check is needed.", "1", "r/t_lim", intermediate=True),
            Output(
                "elastic_pressure_factor", "Factor with internal pressure, elastic.", "1", "α_pe", intermediate=True
            ),
            Output(
                "plastic_pressure_factor",
                "Factor with internal pressure, plastic at the ends.",
                "1",
                "α_pp",
                intermediate=True,
            ),
            Output("weld_factor", "Factor for welds across the stress.", "1", "ρ_w", intermediate=True),
        ),
        formulas=(
            "σ_x,Rd = α_x·ρ_w·χ_x·f_o/γ_M1; full strength for r/t ≤ 0.03·E/f_o",
            "σ_x,cr = 0.605·E·C_x·t/r, λ_x = √(f_o/σ_x,cr), ω = l/√(r·t)",
            "C_x = 1.36 − 1.83/ω + 2.07/ω² (short), 1, 1 − (0.2/C_xb)·(2·ω·t/r − 1) ≥ 0.6 (long)",
            "α_x = 1/(1 + 2.60·((1/Q)·√(0.6·E/f_o)·(λ_x − λ_0))^1.44)",
            "χ = 1/(φ + √(φ² − λ²)) ≤ 1, φ = 0.5·(1 + μ·(λ − λ_0) + λ²)",
            "α_pe = α_x + (1 − α_x)·p̄/(p̄ + 0.3/√α_x), p̄ = p·r/(t·σ_x,cr)",
            "α_pp = (1 − (p̄/λ_x²)²)·(1 − 1/(1.12 + s^1.5))·(s² + 1.21·λ_x²)/(s² + s), s = r/(400·t)",
            "ρ_w = ω_0 + (1 − ω_0)·(λ − λ_0)/(λ_w − λ_0), from ω_0 to 1",
            "λ_w = λ_0 + 1.39·(1 − ρ_o,haz)·(λ_w0 − λ_0) ≤ λ_w0",
        ),
        assumptions=(
            "The shell is a smooth cylinder of even thickness with ends that stay round.",
            "The shape is within the tolerances of the chosen class.",
        ),
        limitations=(
            SHELL_NOTE,
            "Compression along the axis alone. Use mechanical/A-9203 for stresses acting together.",
            "Openings, cones, stiffeners and local loads need further checks.",
            (
                "Table 6.5 prints λ_w without λ_0 in front, which can fall below λ_0. λ_0 is added here, which "
                "is on the safe side."
            ),
        ),
        sources=(
            en1999_5("A.1.2, A.1.5, A.3 and 6.2.4.4, tables A.1 to A.4 and 6.5", "Meridional buckling of cylinders."),
        ),
        related=(
            "mechanical/A-9202",
            "mechanical/A-9203",
            "mechanical/A-9209",
            "mechanical/A-1203",
        ),
        formula=_formula,
    )
)
