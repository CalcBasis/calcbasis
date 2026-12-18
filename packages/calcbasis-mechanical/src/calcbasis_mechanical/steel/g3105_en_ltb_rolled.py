"""mechanical/G-3105 — lateral-torsional buckling of rolled and equivalent welded sections, EN 1993-1-1 clause 6.3.2.3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from .g3104_en_ltb_general import ALPHA_LT, common_inputs, reduction_factor, slenderness

CALC_ID = "mechanical/G-3105"

EN_1993 = Source(
    title="EN 1993-1-1, Eurocode 3: Design of steel structures — General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="6.3.2.3, tables 6.5 and 6.6 (2005 edition)",
    note="χ_LT for rolled sections and equivalent welded sections with the plateau λ̄_LT,0 (at most 0.4) and "
    "the factor β (at least 0.75), the limits χ_LT ≤ 1 and χ_LT ≤ 1/λ̄_LT², and the modification by the factor "
    "f for the moment distribution between restraints. Method cited; text not reproduced. "
    "Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-18.",
)


def _formula(v, ctx):
    modulus, fy = v["section_modulus"], v["yield_strength"]
    lam = slenderness(modulus, fy, v["critical_moment"])
    phi, chi = reduction_factor(lam, ALPHA_LT[v["buckling_curve"]], v["plateau"], v["beta"])
    chi = min(chi, 1.0 / lam**2)
    f = min(1.0, 1.0 - 0.5 * (1.0 - v["kc"]) * (1.0 - 2.0 * (lam - 0.8) ** 2))
    chi_mod = min(1.0, 1.0 / lam**2, chi / f)
    resistance = chi_mod * modulus * fy / v["gamma_m1"] / 1.0e6
    out = {
        "buckling_resistance": resistance,
        "reduction_factor_modified": chi_mod,
        "reduction_factor": chi,
        "slenderness": lam,
        "factor_f": f,
        "phi": phi,
    }
    if v["design_moment"] is not None:
        out["utilization"] = v["design_moment"] / resistance
        if out["utilization"] > 1.0:
            ctx.warn(
                "resistance_exceeded",
                f"The design moment is {out['utilization']:.2f} times the lateral-torsional buckling resistance.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lateral-torsional buckling, rolled and equivalent welded sections (EN 1993-1-1 6.3.2.3)",
        version="1.0.0",
        summary=(
            "Design buckling resistance M_b,Rd of a laterally unrestrained beam of rolled or equivalent welded "
            "I section by EN 1993-1-1 clause 6.3.2.3: χ_LT with the plateau λ̄_LT,0 = 0.4 and β = 0.75, limited "
            "to 1 and to 1/λ̄_LT², and the modified factor χ_LT,mod = χ_LT/f that allows for the moment "
            "distribution between lateral restraints through the correction factor k_c. The elastic critical "
            "moment M_cr is an input."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "lateral-torsional buckling",
            "rolled sections",
            "equivalent welded sections",
            "chi LT mod",
            "kc factor",
            "Mb,Rd",
            "欧标",
            "侧扭屈曲",
            "轧制截面",
            "梁整体稳定",
            "整体稳定系数",
        ),
        inputs=(
            *common_inputs(
                "Lateral-torsional buckling curve from table 6.5. Rolled I sections: b for h/b ≤ 2, c for "
                "h/b > 2. Welded I sections: c for h/b ≤ 2, d for h/b > 2. No default: it depends on the section."
            ),
            Param(
                "kc",
                "Correction factor k_c for the moment distribution between lateral restraints (table 6.6): 1.0 "
                "for uniform moment, 1/(1.33 − 0.33·ψ) for a linear diagram with end-moment ratio ψ, 0.94 for a "
                "uniformly loaded simple span, 0.86 for a central point load on a simple span.",
                symbol="k_c",
                default=1.0,
                default_reason="uniform moment, which gives f = 1 and no increase of χ_LT",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "plateau",
                "Plateau length λ̄_LT,0.",
                symbol="λ̄_LT,0",
                default=0.4,
                default_reason="the maximum value EN 1993-1-1 recommends for rolled and equivalent welded sections; "
                "the National Annex may set a smaller one",
                hard_min=0.0,
                hard_max=0.4,
            ),
            Param(
                "beta",
                "Factor β.",
                symbol="β",
                default=0.75,
                default_reason="the minimum value EN 1993-1-1 recommends; the National Annex may set a larger one",
                hard_min=0.75,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("buckling_resistance", "Design lateral-torsional buckling resistance.", "kN*m", "M_b,Rd"),
            Output("reduction_factor_modified", "Modified reduction factor χ_LT/f.", "1", "χ_LT,mod"),
            Output("reduction_factor", "Reduction factor before the modification.", "1", "χ_LT"),
            Output("slenderness", "Non-dimensional slenderness √(W_y·f_y/M_cr).", "1", "λ̄_LT"),
            Output("utilization", "M_Ed/M_b,Rd (when the moment is given).", "1"),
            Output("factor_f", "Modification factor for the moment distribution.", "1", "f", intermediate=True),
            Output("phi", "Auxiliary value Φ_LT.", "1", "Φ_LT", intermediate=True),
        ),
        formulas=(
            "λ̄_LT = √(W_y·f_y/M_cr)",
            "Φ_LT = 0.5·(1 + α_LT·(λ̄_LT − λ̄_LT,0) + β·λ̄_LT²)",
            "χ_LT = 1/(Φ_LT + √(Φ_LT² − β·λ̄_LT²)),   χ_LT ≤ 1 and χ_LT ≤ 1/λ̄_LT²",
            "f = 1 − 0.5·(1 − k_c)·(1 − 2·(λ̄_LT − 0.8)²) ≤ 1",
            "χ_LT,mod = χ_LT/f,   χ_LT,mod ≤ 1 and χ_LT,mod ≤ 1/λ̄_LT²",
            "M_b,Rd = χ_LT,mod·W_y·f_y/γ_M1",
        ),
        assumptions=(
            "Uniform rolled or equivalent welded I section bent about its major axis, ends restrained against twist.",
        ),
        limitations=(
            "M_cr is not calculated here.",
            "Other cross-sections use the general case of clause 6.3.2.2 (G-3104).",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-3104", "mechanical/G-3101", "mechanical/G-1403"),
        formula=_formula,
    )
)
