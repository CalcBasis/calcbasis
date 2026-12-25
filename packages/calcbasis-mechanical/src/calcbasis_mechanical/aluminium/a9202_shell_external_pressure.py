"""mechanical/A-9202 — external pressure on aluminium cylinders (EN 1999-1-5)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, Param, register

from ._en1999 import CLASS, GAMMA_1, PROOF, YOUNG, choice, load, need, outside, passes, positive
from ._sheet_shell import SHELL_NOTE, TOLERANCE, en1999_5, imperfection, weld_factor

CALC_ID = "mechanical/A-9202"
LOAD = "hoop"
# table A.5 and A.6: C for medium length; short: C + a/omega^n - b/omega^3
ENDS = {
    "bc1_bc1": (1.5, 10.0, 2.0, 5.0),
    "bc1_bc2": (1.25, 8.0, 2.0, 4.0),
    "bc2_bc2": (1.0, 3.0, 1.35, 0.0),
    "bc1_bc3": (0.6, 1.0, 2.0, 0.3),
}


def _formula(v, ctx):
    radius, t, proof = v["radius"], v["thickness"], v["proof_strength"]
    slim, omega = radius / t, v["length"] / sqrt(radius * t)
    middle, first, power, second = ENDS[v["ends"]]
    if omega / middle <= 20.0:
        # the short-cylinder factor holds up to omega/C = 20 with C of the medium length
        factor = middle + first / omega**power - second / omega**3
    else:
        factor = middle
    if omega / middle >= 1.63 * slim:
        factor = middle
        critical = YOUNG / slim**2 * (0.275 + 2.03 * (middle * slim / omega) ** 4)
    else:
        critical = 0.92 * YOUNG * factor / omega / slim
    if critical <= 0.0:
        raise outside(
            CALC_ID,
            "the cylinder is too short for the buckling formula of this end condition.",
            "Check length; the formula needs a length of several times √(r·t).",
        )
    slender = sqrt(proof / critical)
    dent, chi = imperfection(LOAD, v["buckling_class"], v["tolerance_class"], slender)
    limit = 0.21 * sqrt(YOUNG / proof)
    if slim <= limit:
        dent = chi = 1.0
    if v["lap_joints"] == "yes":
        dent *= 0.90
    strength = dent * chi * proof / v["gamma_m1"]
    out = {"length_parameter": omega, "critical_stress": critical, "slenderness": slender, "check_limit": limit}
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
    share = min(1.0, max(0.65, 0.46 * (1.0 + 0.1 * sqrt(factor * slim / omega))))
    out["wind_factor"] = share
    pressure = v["external_pressure"] + share * v["wind_pressure"]
    out["hoop_stress"] = pressure / 1.0e3 * slim
    out["resistance"] = strength
    out["pressure_resistance"] = strength / slim * 1.0e3
    out["utilization"] = out["hoop_stress"] / strength
    passes(ctx, out["utilization"], "The shell")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="External pressure on aluminium cylinders (EN 1999-1-5)",
        version="1.0.1",
        summary=(
            "Buckling resistance of a smooth aluminium cylinder under external pressure, vacuum or wind by "
            "Eurocode 9 part 1-5."
        ),
        keywords=(
            "aluminium cylinder external pressure buckling",
            "vacuum aluminum tank shell buckling",
            "wind buckling silo EN 1999-1-5 A.1.3",
            "欧标 铝圆柱壳 外压屈曲",
            "EN 1999-1-5 铝壳体 环向受压 负压",
        ),
        inputs=(
            positive("radius", "Radius of the middle of the wall.", "mm", "r"),
            positive("thickness", "Thickness of the wall.", "mm", "t"),
            positive("length", "Length of the cylinder between rings or ends that keep it round.", "mm", "l"),
            choice(
                "ends",
                ("Support of the two ends: BC1 is held round and along the axis, BC2 is held round only, BC3 is free."),
                "bc1_bc1",
                "bc1_bc2",
                "bc2_bc2",
                "bc1_bc3",
                default="bc2_bc2",
                default_reason="Usual safe value for ends that stay round.",
            ),
            PROOF,
            GAMMA_1,
            CLASS,
            TOLERANCE,
            load(
                "external_pressure",
                "Even design pressure from outside, or suction inside.",
                "kPa",
                "q_s",
                default=0.0,
                default_reason="None.",
            ),
            load(
                "wind_pressure",
                "Largest design wind pressure at the windward line.",
                "kPa",
                "q_w",
                default=0.0,
                default_reason="No wind.",
            ),
            choice(
                "lap_joints",
                "yes for a wall with lap joints.",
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
            Output("pressure_resistance", "Even external pressure the shell can resist.", "kPa", "q_Rd"),
            Output("resistance", "Design resistance stress.", "MPa", "σ_θ,Rd"),
            Output("utilization", "Stress over resistance; at most 1.", "1", "U"),
            Output("buckling_factor", "Buckling factor χ of the perfect shell.", "1", "χ_θ"),
            Output("imperfection_factor", "Factor for dents.", "1", "α_θ"),
            Output("critical_stress", "Elastic critical stress.", "MPa", "σ_θ,cr"),
            Output("slenderness", "Slenderness of the shell.", "1", "λ_θ", intermediate=True),
            Output("length_parameter", "Length parameter l/√(r·t).", "1", "ω", intermediate=True),
            Output("check_limit", "Up to this r/t no buckling check is needed.", "1", "r/t_lim", intermediate=True),
            Output("hoop_stress", "Hoop stress from the loads.", "MPa", "σ_θ,Ed"),
            Output(
                "wind_factor",
                "Even pressure over the wind pressure at the windward line.",
                "1",
                "k_w",
                intermediate=True,
            ),
            Output("weld_factor", "Factor for welds across the stress.", "1", "ρ_w", intermediate=True),
        ),
        formulas=(
            "σ_θ,Rd = α_θ·ρ_w·χ_θ·f_o/γ_M1; full strength for r/t ≤ 0.21·√(E/f_o)",
            "σ_θ,cr = 0.92·E·(C_θ/ω)·(t/r), λ_θ = √(f_o/σ_θ,cr), ω = l/√(r·t)",
            "long, ω/C_θ ≥ 1.63·r/t: σ_θ,cr = E·(t/r)²·(0.275 + 2.03·(C_θ·r/(ω·t))⁴)",
            "α_θ = 1/(1 + 0.2·(1 − α_ref)·(λ_θ − λ_0)/α_ref²)",
            "χ = 1/(φ + √(φ² − λ²)) ≤ 1, φ = 0.5·(1 + μ·(λ − λ_0) + λ²)",
            "σ_θ,Ed = (q_s + k_w·q_w)·r/t",
            "k_w = 0.46·(1 + 0.1·√(C_θ·r/(ω·t))), from 0.65 to 1",
            "q_Rd = σ_θ,Rd·t/r",
            "ρ_w = ω_0 + (1 − ω_0)·(λ − λ_0)/(λ_w − λ_0), from ω_0 to 1",
            "λ_w = λ_0 + 1.39·(1 − ρ_o,haz)·(λ_w0 − λ_0) ≤ λ_w0",
        ),
        assumptions=(
            "The shell is a smooth cylinder of even thickness with ends that stay round.",
            "The shape is within the tolerances of the chosen class.",
        ),
        limitations=(
            SHELL_NOTE,
            ("The end cases BC2-BC3 and BC3-BC3, for which the code gives no resistance, are not covered."),
            ("Compression along the axis from wind or roof is checked in mechanical/A-9201 and A-9203."),
            (
                "Table 6.5 prints λ_w without λ_0 in front, which can fall below λ_0. λ_0 is added here, which "
                "is on the safe side."
            ),
        ),
        sources=(
            en1999_5("A.1.3, A.3 and 6.2.4.4, tables A.5 to A.8 and 6.5", "Circumferential buckling of cylinders."),
        ),
        related=(
            "mechanical/A-9201",
            "mechanical/A-9203",
            "mechanical/A-9209",
            "mechanical/A-1203",
        ),
        formula=_formula,
    )
)
