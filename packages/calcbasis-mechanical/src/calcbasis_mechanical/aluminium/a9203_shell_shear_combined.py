"""mechanical/A-9203 — shear buckling and combined stresses in aluminium cylinders (EN 1999-1-5)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, Param, register

from ._en1999 import CLASS, GAMMA_1, PROOF, YOUNG, load, need, passes, positive
from ._sheet_shell import SHELL_NOTE, TOLERANCE, en1999_5, imperfection, mechanics, weld_factor

CALC_ID = "mechanical/A-9203"
LOAD = "shear"


def _formula(v, ctx):
    radius, t, proof = v["radius"], v["thickness"], v["proof_strength"]
    slim, omega = radius / t, v["length"] / sqrt(radius * t)
    if omega <= 10.0:
        factor = sqrt(1.0 + 42.0 / omega**3)
    elif omega < 8.7 * slim:
        factor = 1.0
    else:
        factor = sqrt(omega / slim) / 3.0
    critical = 0.75 * YOUNG * factor * sqrt(1.0 / omega) / slim
    slender = sqrt(proof / sqrt(3.0) / critical)
    dent, chi = imperfection(LOAD, v["buckling_class"], v["tolerance_class"], slender)
    limit = 0.16 * (YOUNG / proof) ** 0.67
    if slim <= limit:
        dent = chi = 1.0
    strength = dent * chi * proof / sqrt(3.0) / v["gamma_m1"]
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
    out["resistance"] = strength
    shear = v["shear_stress"] / strength
    out["shear_utilization"] = shear
    parts = {}
    for name in ("axial", "hoop"):
        stress = v[name + "_stress"]
        if stress:
            what = "The " + name + " stress"
            parts[name] = (stress / need(v, name + "_resistance", what), need(v, name + "_factor", what))
        else:
            parts[name] = (0.0, v[name + "_factor"] or 1.0)
    (axial, chi_x), (hoop, chi_h) = parts["axial"], parts["hoop"]
    total = axial ** (1.25 + 0.75 * chi_x) + hoop ** (1.25 + 0.75 * chi_h) - (chi_x * chi_h) ** 2 * axial * hoop
    out["interaction"] = total + shear ** (1.25 + 0.75 * chi)
    out["utilization"] = max(axial, hoop, shear, out["interaction"])
    passes(ctx, out["utilization"], "The shell")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shear and combined stresses in aluminium cylinders (EN 1999-1-5)",
        version="1.0.0",
        summary=(
            "Shear buckling of a smooth aluminium cylinder, and the check of axial, hoop and shear stress "
            "acting together, by Eurocode 9 part 1-5."
        ),
        keywords=(
            "aluminium cylinder shear buckling torsion",
            "combined axial hoop shear aluminum shell",
            "interaction EN 1999-1-5 A.1.6",
            "欧标 铝圆柱壳 剪切屈曲",
            "EN 1999-1-5 铝壳体 组合应力",
        ),
        inputs=(
            positive("radius", "Radius of the middle of the wall.", "mm", "r"),
            positive("thickness", "Thickness of the wall.", "mm", "t"),
            positive("length", "Length of the cylinder between rings or ends that keep it round.", "mm", "l"),
            PROOF,
            GAMMA_1,
            CLASS,
            TOLERANCE,
            load("shear_stress", "Design shear stress in the wall.", "MPa", "τ_Ed"),
            load(
                "axial_stress",
                "Design compression along the axis; 0 for tension.",
                "MPa",
                "σ_x,Ed",
                default=0.0,
                default_reason="None.",
            ),
            positive(
                "axial_resistance",
                "Resistance to compression along the axis (A-9201).",
                "MPa",
                "σ_x,Rd",
                required=False,
            ),
            positive("axial_factor", "Buckling factor χ_x from A-9201.", "1", "χ_x", hard_max=1.0, required=False),
            load(
                "hoop_stress",
                "Design hoop compression; 0 for tension.",
                "MPa",
                "σ_θ,Ed",
                default=0.0,
                default_reason="None.",
            ),
            positive("hoop_resistance", "Resistance to hoop compression (A-9202).", "MPa", "σ_θ,Rd", required=False),
            positive("hoop_factor", "Buckling factor χ_θ from A-9202.", "1", "χ_θ", hard_max=1.0, required=False),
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
            Output("interaction", "Sum of the check of stresses acting together.", "1", "I"),
            Output("shear_utilization", "Shear stress over its resistance.", "1", "U_τ"),
            Output("resistance", "Design resistance stress.", "MPa", "τ_Rd"),
            Output("utilization", "Stress over resistance; at most 1.", "1", "U"),
            Output("buckling_factor", "Buckling factor χ of the perfect shell.", "1", "χ_τ"),
            Output("imperfection_factor", "Factor for dents.", "1", "α_τ"),
            Output("critical_stress", "Elastic critical stress.", "MPa", "τ_cr"),
            Output("slenderness", "Slenderness of the shell.", "1", "λ_τ", intermediate=True),
            Output("length_parameter", "Length parameter l/√(r·t).", "1", "ω", intermediate=True),
            Output("check_limit", "Up to this r/t no buckling check is needed.", "1", "r/t_lim", intermediate=True),
            Output("weld_factor", "Factor for welds across the stress.", "1", "ρ_w", intermediate=True),
        ),
        formulas=(
            "τ_Rd = α_τ·ρ_w·χ_τ·f_o/(√3·γ_M1); full strength for r/t ≤ 0.16·(E/f_o)^0.67",
            "τ_cr = 0.75·E·C_τ·√(1/ω)·(t/r), λ_τ = √(f_o/(√3·τ_cr)), ω = l/√(r·t)",
            "C_τ = √(1 + 42/ω³) up to ω = 10, then 1; from ω = 8.7·r/t: (1/3)·√(ω·t/r)",
            "α_τ = 1/(1 + 0.2·(1 − α_ref)·(λ_τ − λ_0)/α_ref²)",
            "χ = 1/(φ + √(φ² − λ²)) ≤ 1, φ = 0.5·(1 + μ·(λ − λ_0) + λ²)",
            "I = U_x^k_x + U_θ^k_θ − (χ_x·χ_θ)²·U_x·U_θ + U_τ^k_τ",
            "k = 1.25 + 0.75·χ for each direction; U_x = σ_x,Ed/σ_x,Rd, U_θ and U_τ alike",
            "U = largest of U_x, U_θ, U_τ and I",
            "ρ_w = ω_0 + (1 − ω_0)·(λ − λ_0)/(λ_w − λ_0), from ω_0 to 1",
            "λ_w = λ_0 + 1.39·(1 − ρ_o,haz)·(λ_w0 − λ_0) ≤ λ_w0",
        ),
        assumptions=(
            "The shell is a smooth cylinder of even thickness with ends that stay round.",
            "The shape is within the tolerances of the chosen class.",
            "The ends keep their shape and do not turn about the axis.",
        ),
        limitations=(
            SHELL_NOTE,
            (
                "The code prints τ_cr without the term √(1/ω). It is added here: only with it does the value "
                "agree with the theory of torsion of cylinders and with the value for long cylinders."
            ),
            (
                "Table 6.5 prints λ_w without λ_0 in front, which can fall below λ_0. λ_0 is added here, which "
                "is on the safe side."
            ),
            ("The check together may be left out close to the ends, within the smaller of 0.1·l and 0.16·r·√(r/t)."),
        ),
        sources=(
            en1999_5(
                "A.1.4, A.1.6, 6.2.4.4 and 6.3, tables A.9 to A.11 and 6.5", "Shear buckling and combined stresses."
            ),
            mechanics(
                "Torsional buckling of cylinders",
                "The term √(1/ω) in the critical shear stress was checked against the closed solutions of the theory of thin cylinders.",
            ),
        ),
        related=(
            "mechanical/A-9201",
            "mechanical/A-9202",
            "mechanical/A-9209",
            "mechanical/A-1203",
        ),
        formula=_formula,
    )
)
