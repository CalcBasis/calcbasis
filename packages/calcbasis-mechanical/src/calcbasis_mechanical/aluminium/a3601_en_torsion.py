"""mechanical/A-3601 — torsion of aluminium sections (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, GAMMA_1, PROOF, choice, en1999, load, need, passes, positive

CALC_ID = "mechanical/A-3601"


def _formula(v, ctx):
    strength, out = v["proof_strength"] / v["gamma_m1"], {}
    if v["torsion"] == "uniform":
        modulus = need(v, "plastic_torsion_modulus", "Torsion without warping")
        out["resistance"] = modulus * strength / sqrt(3.0) / 1.0e6
        use = need(v, "torque", "Torsion without warping") / out["resistance"]
    else:
        direct = (v["bending_stress"] + v["warping_stress"]) / strength
        slide = sqrt(3.0) * (v["torsion_shear"] + v["warping_shear"] + v["force_shear"]) / strength
        out["direct_ratio"], out["shear_ratio"] = direct, slide
        out["yield_criterion"] = direct**2 + slide**2
        use = max(direct, slide, out["yield_criterion"] / v["yield_constant"])
    passes(ctx, use, "The section")
    return {"utilization": use, **out}


register(
    Calculation(
        id=CALC_ID,
        name="Torsion of aluminium sections (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Check of an aluminium section in torsion by Eurocode 9: torque against the resistance without "
            "warping, or the stresses at one point when warping is held back."
        ),
        keywords=(
            "torsion resistance aluminium Eurocode 9",
            "warping torsion stress check aluminum",
            "yield criterion 6.15 aluminium shear and direct stress",
            "铝合金 扭转 承载力",
            "欧标 铝合金 约束扭转 应力校核",
        ),
        inputs=(
            choice(
                "torsion",
                (
                    "uniform: torque without warping, as in hollow sections; warping: open sections, by stresses at "
                    "a point."
                ),
                "uniform",
                "warping",
            ),
            load("torque", "Design torque.", "kN*m", "T_Ed", required=False),
            positive("plastic_torsion_modulus", "Plastic torsion modulus.", "mm**3", "W_T,pl", required=False),
            load(
                "bending_stress",
                "Direct stress from bending and axial force at the point.",
                "MPa",
                "σ_x",
                default=0.0,
                default_reason="Torsion only.",
            ),
            load(
                "warping_stress",
                "Direct stress from warping (bimoment) at the point.",
                "MPa",
                "σ_w",
                default=0.0,
                default_reason="No warping stress.",
            ),
            load(
                "torsion_shear",
                "Shear stress from uniform torsion.",
                "MPa",
                "τ_t",
                default=0.0,
                default_reason="May be ignored in I-sections.",
            ),
            load(
                "warping_shear",
                "Shear stress from warping.",
                "MPa",
                "τ_w",
                default=0.0,
                default_reason="No warping shear.",
            ),
            load(
                "force_shear",
                "Shear stress from the shear force.",
                "MPa",
                "τ_V",
                default=0.0,
                default_reason="Torsion only.",
            ),
            positive(
                "yield_constant",
                "Constant C of the yield criterion.",
                "1",
                "C",
                hard_min=1.0,
                hard_min_exclusive=False,
                hard_max=1.2,
                default=1.2,
                default_reason="Recommended value; a national annex may set another.",
            ),
            PROOF,
            GAMMA_1,
        ),
        outputs=(
            Output("utilization", "Load over resistance; at most 1.", "1", "U"),
            Output("resistance", "Torque resistance without warping.", "kN*m", "T_Rd"),
            Output("yield_criterion", "Value of the yield criterion; at most C.", "1", "K_y"),
            Output("direct_ratio", "Direct stress over strength.", "1", "r_σ"),
            Output("shear_ratio", "Shear stress over shear strength.", "1", "r_τ"),
        ),
        formulas=(
            "uniform: T_Rd = W_T,pl·f_o/(√3·γ_M1), U = T_Ed/T_Rd",
            "warping: r_σ = (σ_x + σ_w)/(f_o/γ_M1), r_τ = √3·(τ_t + τ_w + τ_V)/(f_o/γ_M1)",
            "K_y = r_σ² + r_τ² ≤ C, U = max(r_σ; r_τ; K_y/C)",
        ),
        assumptions=("The section keeps its shape. All stresses act at the same point and add up.",),
        limitations=(
            EN_NOTE,
            ("The stresses come from an elastic analysis with the torsion and warping constants (A-1401, A-1402)."),
            "Slender walls of hollow sections buckle in shear first; check them as webs (A-5203).",
        ),
        sources=(en1999("6.2.7.1, 6.2.7.2 and 6.2.1(5)", "Torsion and the yield criterion."),),
        related=(
            "mechanical/A-3602",
            "mechanical/A-1401",
            "mechanical/A-1402",
        ),
        formula=_formula,
    )
)
