"""mechanical/G-7193 — lateral torsional buckling of a girder with one flange transition between braces, FHWA handbook volume 20 appendix C."""

from __future__ import annotations

from math import cos, pi, sin, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aashto_girder import flange_radius, lateral_torsional_stress, moment_gradient, onset_stress
from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7193"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _column_ratio(alpha, beta):
    """Buckling load of a pinned column with one step, over that of the column with the larger inertia."""
    if beta == 1.0:
        return 1.0

    def slope(chi):
        k2, k1 = pi * sqrt(chi), pi * sqrt(chi * beta)
        a, b = k1 * (1.0 - alpha), k2 * alpha
        return k2 * sin(a) * cos(b) + k1 * cos(a) * sin(b)

    low = 1.0 / beta
    step = (1.0 - low) / 1000.0
    high = low + step
    while high < 1.0 and slope(high) > 0.0:
        low, high = high, high + step
    for _ in range(80):
        middle = 0.5 * (low + high)
        low, high = (middle, high) if slope(middle) > 0.0 else (low, middle)
    return 0.5 * (low + high)


def _resistance(critical, fyc, fyw, rb, rh):
    top, onset = rb * rh * fyc, onset_stress(fyc, fyw)
    if critical >= pi**2 * fyc:
        return top
    if critical < onset:
        return critical
    part = (pi * sqrt(fyc / critical) - 1.0) / (pi * sqrt(fyc / onset) - 1.0)
    return (1.0 - (1.0 - onset / (rh * fyc)) * part) * top


def _formula(v, ctx):
    b2, t2, b1, t1 = v["flange_width"], v["flange_thickness"], v["small_flange_width"], v["small_flange_thickness"]
    length, long = v["unbraced_length"] * 1000.0, v["large_section_length"] * 1000.0
    fy2, fy1 = v["yield_strength"], v["small_yield_strength"] or v["yield_strength"]
    fyw, ratio = v["web_yield_strength"], v["moment_ratio"]
    if long >= length:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the larger section is as long as the unbraced length. No result is returned.",
            hint="Enter the length from the brace with the larger moment to the flange transition.",
        )
    alpha, beta = long / length, t2 * b2**3 / (t1 * b1**3)
    if beta < 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the flange at the larger moment is the smaller one. No result is returned.",
            hint="The method needs the larger flange at the brace with the larger moment.",
        )
    if alpha >= 0.8:
        ctx.warn("step_may_be_ignored", "The step is within 20 % of the length from the brace with the smaller moment.")
    share = 1.0 + alpha * (ratio - 1.0)
    if share <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the moment has changed sign at the flange transition. No result is returned.",
            hint="The smaller flange is then in tension. Check the larger section with mechanical/G-7184.",
        )
    chi = _column_ratio(alpha, beta)
    cb = moment_gradient(ratio)
    radius = flange_radius(b2, t2, v["web_compression_depth"], v["web_thickness"])
    rb2, rb1, s2, s1 = (
        v["load_shedding_factor"],
        v["small_load_shedding_factor"],
        v["section_modulus"],
        v["small_section_modulus"],
    )
    critical2 = chi * lateral_torsional_stress(cb, rb2, v["elastic_modulus"], length, radius)
    critical1 = critical2 * share * s2 / s1 * rb1 / rb2
    f2 = _resistance(critical2, fy2, fyw or fy2, rb2, v["hybrid_factor"])
    f1 = _resistance(critical1, fy1, fyw or fy1, rb1, v["small_hybrid_factor"])
    m2, m1 = f2 * s2 / 1000.0, f1 * s1 / 1000.0 / share
    out = {
        "resistance_large": f2,
        "resistance_small": f1,
        "moment_resistance": min(m2, m1),
        "column_ratio": chi,
        "critical_stress_large": critical2,
        "critical_stress_small": critical1,
        "gradient_factor": cb,
        "length_ratio": alpha,
        "inertia_ratio": beta,
        "moment_share": share,
        "radius_of_gyration": radius,
    }
    if v["moment"] is not None:
        out["utilisation"] = v["moment"] / (v["bending_factor"] * out["moment_resistance"])
        if out["utilisation"] > 1.0:
            ctx.warn("overstressed", "The moment is above the design resistance.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lateral torsional buckling of a girder with a flange transition between braces",
        version="1.0.0",
        summary="Lateral torsional buckling resistance of the compression flange when its size changes once between two braces, from the buckling load of a stepped column.",
        keywords=(
            "stepped flange lateral torsional buckling",
            "flange transition within unbraced length",
            "nonprismatic girder LTB resistance",
            "stepped column buckling ratio",
            "变截面翼缘 侧扭屈曲",
            "翼缘 变厚 无支撑长度",
            "阶形 钢梁 整体稳定",
        ),
        inputs=(
            Param(
                "flange_width",
                "Width of the larger compression flange, at the larger moment.",
                unit="mm",
                symbol="b_fc2",
                **_POS,
            ),
            Param("flange_thickness", "Thickness of the larger compression flange.", unit="mm", symbol="t_fc2", **_POS),
            Param("small_flange_width", "Width of the smaller compression flange.", unit="mm", symbol="b_fc1", **_POS),
            Param(
                "small_flange_thickness",
                "Thickness of the smaller compression flange.",
                unit="mm",
                symbol="t_fc1",
                **_POS,
            ),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
            Param(
                "web_compression_depth",
                "Depth of the web in compression in the larger section.",
                unit="mm",
                symbol="D_c",
                **_POS,
            ),
            Param(
                "section_modulus",
                "Section modulus for the compression flange, larger section.",
                unit="cm^3",
                symbol="S_xc2",
                **_POS,
            ),
            Param(
                "small_section_modulus",
                "Section modulus for the compression flange, smaller section.",
                unit="cm^3",
                symbol="S_xcs",
                **_POS,
            ),
            Param("yield_strength", "Yield strength of the larger flange.", unit="MPa", symbol="F_yc2", **_POS),
            Param(
                "small_yield_strength",
                "Yield strength of the smaller flange. Without it, that of the larger flange.",
                unit="MPa",
                symbol="F_yc1",
                required=False,
                **_POS,
            ),
            Param(
                "web_yield_strength",
                "Yield strength of the web. Without it, that of the flanges.",
                unit="MPa",
                symbol="F_yw",
                required=False,
                **_POS,
            ),
            Param("unbraced_length", "Distance between the braces.", unit="m", symbol="L_b", **_POS),
            Param(
                "large_section_length",
                "Length of the larger section, from the brace with the larger moment to the step.",
                unit="m",
                symbol="L_2",
                **_POS,
            ),
            Param(
                "moment_ratio",
                "Smaller over larger end moment. Negative when the moment changes sign.",
                unit="1",
                symbol="M_1/M_2",
                hard_min=-1.0,
                hard_max=1.0,
            ),
            Param(
                "moment",
                "Factored moment at the brace with the larger moment.",
                unit="kN*m",
                symbol="M_2",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "load_shedding_factor",
                "Web load-shedding factor of the larger section.",
                unit="1",
                symbol="R_b2",
                default=1.0,
                default_reason="The web is not slender.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "small_load_shedding_factor",
                "Web load-shedding factor of the smaller section.",
                unit="1",
                symbol="R_b1",
                default=1.0,
                default_reason="The web is not slender.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "hybrid_factor",
                "Hybrid factor of the larger section.",
                unit="1",
                symbol="R_h2",
                default=1.0,
                default_reason="Same strength in web and flanges.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "small_hybrid_factor",
                "Hybrid factor of the smaller section.",
                unit="1",
                symbol="R_h1",
                default=1.0,
                default_reason="Same strength in web and flanges.",
                hard_max=1.0,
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
            Param(
                "bending_factor",
                "Resistance factor for bending.",
                unit="1",
                symbol="φ_f",
                default=1.0,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output(
                "moment_resistance",
                "Nominal moment at the larger end when one of the sections reaches its resistance.",
                "kN*m",
                "M_n2",
            ),
            Output("resistance_large", "Nominal stress resistance at the larger moment.", "MPa", "F_nc2"),
            Output("resistance_small", "Nominal stress resistance of the smaller section at the step.", "MPa", "F_ncs"),
            Output("utilisation", "Moment over the design resistance.", "1", "U"),
            Output("column_ratio", "Buckling load of the stepped column over that of the larger column.", "1", "χ"),
            Output(
                "critical_stress_large",
                "Elastic buckling stress at the larger moment.",
                "MPa",
                "F_cr2",
                intermediate=True,
            ),
            Output(
                "critical_stress_small",
                "Stress in the smaller section at that moment.",
                "MPa",
                "F_crs",
                intermediate=True,
            ),
            Output("gradient_factor", "Moment gradient factor.", "1", "C_b", intermediate=True),
            Output(
                "length_ratio", "Length of the larger section over the unbraced length.", "1", "α_2", intermediate=True
            ),
            Output("inertia_ratio", "Ratio of the lateral inertias of the flanges.", "1", "β", intermediate=True),
            Output("moment_share", "Moment at the step over the larger end moment.", "1", "M_s/M_2", intermediate=True),
            Output(
                "radius_of_gyration",
                "Effective radius of gyration of the larger flange.",
                "mm",
                "r_t2",
                intermediate=True,
            ),
        ),
        formulas=(
            "α_2 = L_2/L_b, β = t_fc2·b_fc2³/(t_fc1·b_fc1³)",
            "tan(k_1·(1 − α_2))/k_1 + tan(k_2·α_2)/k_2 = 0, k_2 = π·√χ, k_1 = π·√(χ·β)",
            "C_b = 1.75 − 1.05·(M_1/M_2) + 0.3·(M_1/M_2)² ≤ 2.3",
            "F_cr2 = χ·C_b·R_b2·π²·E/(L_b/r_t2)²",
            "M_s/M_2 = 1 + α_2·(M_1/M_2 − 1)",
            "F_crs = F_cr2·(S_xc2/S_xcs)·(R_b1/R_b2)·(M_s/M_2)",
            "F_cr ≥ π²·F_yc: F_nc = R_b·R_h·F_yc",
            "F_yr ≤ F_cr < π²·F_yc: F_nc = [1 − (1 − F_yr/(R_h·F_yc))·κ]·R_b·R_h·F_yc",
            "κ = (π·√(F_yc/F_cr) − 1)/(π·√(F_yc/F_yr) − 1)",
            "F_cr < F_yr: F_nc = F_cr, F_yr = min(0.7·F_yc, F_yw) ≥ 0.5·F_yc",
            "M_n2 = min(F_nc2·S_xc2, F_ncs·S_xcs/(M_s/M_2))",
        ),
        assumptions=(
            "The flange has one step between the braces, with the larger flange at the larger moment.",
            "The moment is taken as a straight line between the braces.",
            "The ratio χ is worked out for a pinned column with one step, in place of the chart in the handbook.",
        ),
        limitations=(
            "Local buckling of the flange must be checked with mechanical/G-7184.",
            "Lateral bending of the flange is not included.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(fhwa("i_girder", "Appendix C (equations C1 to C9 and Figure C1)"),),
        related=(
            "mechanical/G-7184",
            "mechanical/G-7185",
            "mechanical/G-7191",
        ),
        formula=_formula,
    )
)
