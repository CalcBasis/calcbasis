"""mechanical/G-5404 — hybrid girders (flange steel stronger than web steel), EN 1993-1-5 4.3(6) to (8)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g5004_en_internal_element_effective_width import internal_factor, internal_reduction, plate_slenderness

CALC_ID = "mechanical/G-5404"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_5 = Source(
    title="EN 1993-1-5, Eurocode 3: Design of steel structures — Plated structural elements",
    publisher="CEN",
    license_status="method_cited",
    section="1.3.9, 4.3(6) to (8) and NOTE; 4.4(2) and table 4.1 (2006 edition with corrigendum AC:2009)",
    note="Hybrid girders (higher grade in the flanges) may have f_yf up to φ_h·f_yw provided that (a) the "
    "increase of flange stresses caused by yielding of the web is allowed for by limiting the web stresses to "
    "f_yw and (b) f_yf is used in determining the effective area of the web. NOTE: φ_h may be set in the "
    "National Annex; φ_h = 2.0 is recommended. (7) serviceability and fatigue effects of the hybrid section may "
    "then be ignored; (8) the stress range limit of EN 1993-1-9 may be taken as 1.5f_yf. Web effective width by "
    "4.4(2) with k_σ from table 4.1 and ε = √(235/f_yf). Method cited; text not reproduced. Checked against a "
    "public copy of EN 1993-1-5:2006 (PDF page 16) on 2026-12-20.",
)


def _formula(v, ctx):
    fyf, fyw, phi_h = v["flange_yield_strength"], v["web_yield_strength"], v["hybrid_factor"]
    ratio = fyf / fyw
    if ratio < 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply: f_yf/f_yw = {ratio:.2f} < 1. EN 1993-1-5 1.3.9 assumes the higher grade "
            "is in the flanges. No result is returned.",
            hint="With the stronger steel in the web, design the girder as homogeneous with the lower f_y.",
        )
    out = {
        "strength_ratio": ratio,
        "ratio_limit": phi_h,
        "web_epsilon": (235.0 / fyf) ** 0.5,
        "fatigue_stress_range_limit": 1.5 * fyf,
        "web_stress_limit": fyw,
    }
    if ratio > phi_h:
        ctx.warn(
            "ratio_exceeds_limit",
            f"f_yf/f_yw = {ratio:.2f} > φ_h = {phi_h:g}: 4.3(6) does not allow this combination.",
        )
    sigma = v["web_stress"]
    if sigma is not None:
        out["web_stress_utilization"] = sigma / fyw
        if sigma > fyw * (1.0 + 1e-12):
            ctx.warn("web_stress_exceeds_fyw", "The web stress exceeds f_yw, which 4.3(6)(a) does not allow.")
    width, t = v["web_depth"], v["web_thickness"]
    if (width is None) != (t is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID} needs both web_depth and web_thickness for the effective web.",
            hint="Give both, or neither.",
        )
    if width is not None:
        psi = v["stress_ratio"]
        k = internal_factor(psi)
        lam = plate_slenderness(width, t, fyf, k)
        rho = internal_reduction(lam, psi)
        out.update(
            {
                "buckling_factor": k,
                "web_slenderness": lam,
                "web_reduction": rho,
                "homogeneous_reduction": internal_reduction(plate_slenderness(width, t, fyw, k), psi),
            }
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hybrid girders: flange and web of different steel grades (EN 1993-1-5 4.3(6))",
        version="1.0.0",
        summary=(
            "Checks a hybrid plate girder (flanges of a higher steel grade than the web) against EN 1993-1-5 "
            "4.3(6): f_yf ≤ φ_h·f_yw with φ_h = 2.0 recommended, web stresses limited to f_yw, and the effective "
            "web found with f_yf. Gives the web ρ with f_yf and, for comparison, with f_yw, and the fatigue "
            "stress range limit 1.5f_yf of 4.3(8)."
        ),
        keywords=(
            "EN 1993-1-5",
            "hybrid girder",
            "hybrid plate girder",
            "flange and web different grades",
            "phi_h",
            "effective web",
            "Eurocode 3",
            "欧标",
            "混合钢梁",
            "翼缘腹板不同钢号",
            "组合钢板梁",
        ),
        inputs=(
            Param(
                "flange_yield_strength",
                "Yield strength of the flanges f_yf.",
                unit="MPa",
                symbol="f_yf",
                soft_min=235.0,
                soft_max=700.0,
                range_reason="EN 1993-1-1 and 1-12 grades S235 to S700.",
                **_POS,
            ),
            Param(
                "web_yield_strength",
                "Yield strength of the web f_yw.",
                unit="MPa",
                symbol="f_yw",
                soft_min=235.0,
                soft_max=700.0,
                range_reason="EN 1993-1-1 and 1-12 grades S235 to S700.",
                **_POS,
            ),
            Param(
                "hybrid_factor",
                "Limit φ_h on f_yf/f_yw.",
                symbol="φ_h",
                default=2.0,
                default_reason="value recommended in the NOTE to 4.3(6); a National Annex may set another",
                hard_min=1.0,
            ),
            Param(
                "web_stress",
                "Design stress in the web σ_w,Ed, to check against f_yw (optional).",
                unit="MPa",
                symbol="σ_w,Ed",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "web_depth",
                "Web depth b̄ for the effective width (optional).",
                unit="mm",
                symbol="b̄",
                required=False,
                **_POS,
            ),
            Param(
                "web_thickness",
                "Web thickness t_w (optional, with web_depth).",
                unit="mm",
                symbol="t_w",
                required=False,
                **_POS,
            ),
            Param(
                "stress_ratio",
                "Stress ratio ψ = σ2/σ1 over the web, 1 to −3.",
                symbol="ψ",
                default=-1.0,
                default_reason="pure bending of a doubly symmetric girder",
                hard_min=-3.0,
                hard_max=1.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("strength_ratio", "f_yf/f_yw.", "1"),
            Output("ratio_limit", "φ_h.", "1", "φ_h"),
            Output("web_reduction", "ρ of the web with ε from f_yf (4.3(6)(b)).", "1", "ρ"),
            Output("web_stress_limit", "f_yw, the limit on web stresses (4.3(6)(a)).", "MPa"),
            Output("fatigue_stress_range_limit", "1.5f_yf (4.3(8)).", "MPa"),
            Output("web_stress_utilization", "σ_w,Ed/f_yw.", "1"),
            Output("web_epsilon", "ε = √(235/f_yf).", "1", "ε", intermediate=True),
            Output("buckling_factor", "k_σ of table 4.1.", "1", "k_σ", intermediate=True),
            Output("web_slenderness", "λ̄_p with f_yf.", "1", "λ̄_p", intermediate=True),
            Output("homogeneous_reduction", "ρ with f_yw, for comparison.", "1", intermediate=True),
        ),
        formulas=(
            "f_yf/f_yw ≤ φ_h (φ_h = 2.0 recommended)   4.3(6)",
            "σ_w,Ed ≤ f_yw   4.3(6)(a)",
            "ε = √(235/f_yf); λ̄_p = (b̄/t_w)/(28.4ε√k_σ)   4.3(6)(b), 4.4(2)",
            "ρ = 1 for λ̄_p ≤ 0.5 + √(0.085 − 0.055ψ), else (λ̄_p − 0.055(3 + ψ))/λ̄_p² ≤ 1",
            "Δσ limit = 1.5f_yf   4.3(8)",
        ),
        assumptions=("The web is an internal element; k_σ is taken from table 4.1 for the ψ given.",),
        limitations=(
            "The web stresses themselves (from an analysis that limits them to f_yw) are found by the user.",
            "AISC 360-16 no longer has hybrid girder provisions, so only EN 1993-1-5 is covered.",
        ),
        sources=(EN_1993_1_5,),
        related=("mechanical/G-5004", "mechanical/G-5101"),
        formula=_formula,
    )
)
