"""mechanical/G-7185 — hybrid factor and web load-shedding factor, AASHTO LRFD 6.10.1.10."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7185"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    tw, dn, fyc, e = v["web_thickness"], v["hybrid_web_depth"], v["compression_yield_strength"], v["elastic_modulus"]
    b, t, dc = v["compression_flange_width"], v["compression_flange_thickness"], v["web_compression_depth"]
    beta = 2.0 * dn * tw / v["hybrid_flange_area"]
    rho = min(v["web_yield_strength"] / v["flange_stress"], 1.0)
    rh = (12.0 + beta * (3.0 * rho - rho**3)) / (12.0 + 2.0 * beta)
    awc = 2.0 * dc * tw / (b * t)
    slenderness, limit = 2.0 * dc / tw, 5.7 * sqrt(e / fyc)
    rb = 1.0
    if slenderness > limit:
        rb = min(1.0 - awc / (1200.0 + 300.0 * awc) * (slenderness - limit), 1.0)
        if rb <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the web is too slender, the load-shedding factor is not positive. No result is returned.",
                hint="Use a thicker web or a longitudinal stiffener.",
            )
    return {
        "hybrid_factor": rh,
        "load_shedding_factor": rb,
        "combined_factor": rh * rb,
        "web_flange_ratio": beta,
        "strength_ratio": rho,
        "compression_ratio": awc,
        "web_slenderness": slenderness,
        "slenderness_limit": limit,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hybrid factor and web load-shedding factor of a bridge girder (AASHTO LRFD)",
        version="1.0.0",
        summary="Reduction of the flange resistance of a steel plate girder because a web of lower strength yields early (R_h), and because a slender web buckles in bending (R_b).",
        keywords=(
            "AASHTO hybrid factor Rh",
            "web load-shedding factor Rb",
            "hybrid steel girder HPS 70W flange 50W web",
            "slender web plate girder reduction factor",
            "AASHTO 6.10.1.10",
            "混合钢梁 系数 桥梁 AASHTO",
            "腹板卸载系数 Rb",
            "细长腹板 翼缘强度折减 桥梁",
        ),
        inputs=(
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
            Param("web_yield_strength", "Yield strength of the web.", unit="MPa", symbol="F_yw", **_POS),
            Param(
                "hybrid_web_depth",
                "Larger distance from the elastic neutral axis to the inside of a flange.",
                unit="mm",
                symbol="D_n",
                **_POS,
            ),
            Param(
                "hybrid_flange_area",
                "Area of the flange on that side, with cover plates and, on the deck side, the deck reinforcement.",
                unit="mm^2",
                symbol="A_fn",
                **_POS,
            ),
            Param(
                "flange_stress",
                "Yield strength of that flange, or the higher stress in it when it yields later than the other side.",
                unit="MPa",
                symbol="f_n",
                **_POS,
            ),
            Param("compression_flange_width", "Width of the compression flange.", unit="mm", symbol="b_fc", **_POS),
            Param(
                "compression_flange_thickness", "Thickness of the compression flange.", unit="mm", symbol="t_fc", **_POS
            ),
            Param(
                "web_compression_depth",
                "Depth of the web in compression in the elastic range.",
                unit="mm",
                symbol="D_c",
                **_POS,
            ),
            Param(
                "compression_yield_strength",
                "Yield strength of the compression flange.",
                unit="MPa",
                symbol="F_yc",
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Steel, 29,000 ksi rounded.",
                **_POS,
            ),
        ),
        outputs=(
            Output("hybrid_factor", "Hybrid factor.", "1", "R_h"),
            Output("load_shedding_factor", "Web load-shedding factor.", "1", "R_b"),
            Output("combined_factor", "Product of both factors.", "1", "R_b·R_h"),
            Output("web_flange_ratio", "Web area over flange area for the hybrid factor.", "1", "β", intermediate=True),
            Output("strength_ratio", "Web strength over flange stress.", "1", "ρ", intermediate=True),
            Output(
                "compression_ratio",
                "Web area in compression, doubled, over the flange area.",
                "1",
                "a_wc",
                intermediate=True,
            ),
            Output("web_slenderness", "Web slenderness in compression.", "1", "2·D_c/t_w", intermediate=True),
            Output("slenderness_limit", "Limit of a noncompact web.", "1", "λ_rw", intermediate=True),
        ),
        formulas=(
            "R_h = [12 + β·(3·ρ − ρ³)]/(12 + 2·β)",
            "β = 2·D_n·t_w/A_fn, ρ = F_yw/f_n ≤ 1",
            "R_b = 1 − a_wc/(1200 + 300·a_wc)·(2·D_c/t_w − λ_rw) ≤ 1",
            "a_wc = 2·D_c·t_w/(b_fc·t_fc), λ_rw = 5.7·√(E/F_yc)",
        ),
        assumptions=(
            "R_b = 1 for 2·D_c/t_w ≤ λ_rw, and during construction in every case.",
            "The web has no longitudinal stiffener.",
        ),
        limitations=(
            "For composite sections in positive bending the standard has other rules for D_c and a_wc. Use this for noncomposite sections and negative bending.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(fhwa("i_girder", "10.3.1 (AASHTO LRFD 6.10.1.10.1 and 6.10.1.10.2)"),),
        related=(
            "mechanical/G-7184",
            "mechanical/G-5404",
        ),
        formula=_formula,
    )
)
