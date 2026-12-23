"""mechanical/G-7208 — web of a portal frame member after buckling, GB 51022 clause 7.1.1."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7208"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    big, small, tw = v["large_web_depth"], v["small_web_depth"], v["web_thickness"]
    small = big if small is None else small
    if small > big:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the small end is deeper than the large end. No result is returned.",
            hint="Swap the two web depths.",
        )
    s1, s2, fy = v["large_stress"], v["small_stress"], v["yield_strength"]
    if abs(s2) > s1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the first stress must be the largest compression. No result is returned.",
            hint="Enter compression as positive. If tension is the larger stress, enter it with the size of the compression.",
        )
    beta = s2 / s1
    mean = (big + small) / 2.0
    compressed = mean if beta >= 0.0 else mean / (1.0 - beta)
    k = 16.0 / (sqrt((1.0 + beta) ** 2 + 0.112 * (1.0 - beta) ** 2) + 1.0 + beta)
    stress = fy
    if v["stress_basis"] == "actual":
        stress = min(fy, v["material_factor"] * s1)
    slender = mean / tw / (28.1 * sqrt(k) * sqrt(235.0 / stress))
    rho = min(1.0, 1.0 / (0.243 + slender**1.25) ** 0.9)
    wide = rho * compressed
    first = 2.0 * wide / (5.0 - beta) if beta >= 0.0 else 0.4 * wide
    # Shear
    taper = big / small - 1.0
    length = v["panel_length"] / big
    if length > 3.0 and (taper > 0.0 or v["stiffened"] == "yes"):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the panel is {length:.1f} times as long as deep. The rule covers up to 3. No result is returned.",
            hint="Add transverse stiffeners.",
        )
    omega = 0.41 - 0.897 * length + 0.363 * length**2 - 0.041 * length**3
    eta = 1.0 - omega * sqrt(taper)
    if v["stiffened"] == "no":
        kt = 5.34 * eta
    elif length < 1.0:
        kt = 4.0 + 5.34 / length**2
    else:
        kt = eta * (5.34 + 4.0 / length**2)
    ls = big / tw / (37.0 * sqrt(kt) * sqrt(235.0 / fy))
    after = min(1.0, 1.0 / (0.51 + ls**3.2) ** (1.0 / 2.6))
    chi = 1.0 - 0.35 * length**0.2 * taper ** (2.0 / 3.0)
    fv = v["shear_design_strength"]
    strength = min(chi * after * big, small) * tw * fv / 1e3
    out = {
        "effective_width": wide,
        "edge_width": first,
        "axis_width": wide - first,
        "lost_width": compressed - wide,
        "width_factor": rho,
        "shear_strength": strength,
        "plate_slenderness": slender,
        "shear_slenderness": ls,
        "post_buckling_factor": after,
        "taper_factor": chi,
        "buckling_coefficient": k,
        "shear_coefficient": kt,
    }
    if v["shear"] is not None:
        out["shear_use"] = v["shear"] / strength
        buckled = min(1.0, (0.738 + ls**6) ** (-1.0 / 3.0))
        out["stiffener_force"] = max(0.0, v["shear"] - 0.9 * buckled * mean * tw * fv / 1e3)
        if out["shear_use"] > 1.0:
            ctx.warn("shear_too_large", "The shear is above the strength of the web.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Portal frame web after buckling: effective width and shear (GB 51022)",
        version="1.0.0",
        summary="Effective width of the web of a tapered or straight portal frame member under bending and compression, and its shear strength after buckling, GB 51022-2015 clause 7.1.1.",
        keywords=(
            "GB 51022 7.1.1",
            "tapered web shear strength",
            "portal frame web effective width",
            "gabled frame web post-buckling",
            "tapered member tension field",
            "门式刚架 腹板屈曲后强度",
            "楔形腹板 受剪承载力",
            "腹板有效宽度",
            "楔率折减系数",
            "变截面梁腹板",
            "拉力场",
        ),
        inputs=(
            Param("large_web_depth", "Web depth at the deep end of the panel.", unit="mm", symbol="h_w1", **_POS),
            Param(
                "small_web_depth",
                "Web depth at the shallow end. Leave out for a straight member.",
                unit="mm",
                symbol="h_w0",
                required=False,
                **_POS,
            ),
            Param("web_thickness", "Thickness of the web.", unit="mm", symbol="t_w", **_POS),
            Param(
                "large_stress", "Largest compressive stress at the edge of the web.", unit="MPa", symbol="σ_1", **_POS
            ),
            Param(
                "small_stress",
                "Stress at the other edge. Compression positive, tension negative.",
                unit="MPa",
                symbol="σ_2",
            ),
            Param("yield_strength", "Yield strength of the web steel, for ε_k.", unit="MPa", symbol="f_y", **_POS),
            Param("shear_design_strength", "Shear design strength of the web steel.", unit="MPa", symbol="f_v", **_POS),
            Param(
                "panel_length",
                "Spacing of the transverse stiffeners, or the length of the web panel.",
                unit="mm",
                symbol="a",
                **_POS,
            ),
            Param(
                "stiffened",
                "Whether transverse stiffeners bound the panel.",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="The clause asks for stiffeners when shear after buckling is used.",
            ),
            Param(
                "stress_basis",
                "yield: slenderness with the yield strength. actual: with the largest stress times the material factor, allowed when that stress is below the design strength.",
                kind="choice",
                choices=("yield", "actual"),
                default="yield",
                default_reason="Safe choice.",
            ),
            Param(
                "material_factor",
                "Material factor used with the actual stress.",
                unit="1",
                symbol="γ_R",
                default=1.1,
                default_reason="Value of the clause for Q235 and Q345 steel.",
                **_POS,
            ),
            Param("shear", "Design shear force.", unit="kN", symbol="V", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("effective_width", "Effective width of the compressed part of the web.", "mm", "h_e"),
            Output("edge_width", "Part of it at the more compressed edge.", "mm", "h_e1"),
            Output("axis_width", "Part of it at the neutral axis or the other edge.", "mm", "h_e2"),
            Output("lost_width", "Width that does not carry stress.", "mm", "h_c − h_e"),
            Output("shear_strength", "Shear strength of the panel.", "kN", "V_d"),
            Output("shear_use", "Shear over shear strength.", "1", "V/V_d"),
            Output("stiffener_force", "Compression in the middle stiffener from the tension field.", "kN", "N_s"),
            Output("width_factor", "Effective width factor.", "1", "ρ", intermediate=True),
            Output("plate_slenderness", "Slenderness for bending and compression.", "1", "λ_p", intermediate=True),
            Output("shear_slenderness", "Slenderness for shear.", "1", "λ_s", intermediate=True),
            Output("post_buckling_factor", "Shear strength factor after buckling.", "1", "φ_ps", intermediate=True),
            Output("taper_factor", "Reduction for the taper.", "1", "χ_tap", intermediate=True),
            Output("buckling_coefficient", "Buckling coefficient for normal stress.", "1", "k_σ", intermediate=True),
            Output("shear_coefficient", "Buckling coefficient for shear.", "1", "k_τ", intermediate=True),
        ),
        formulas=(
            "h_w = (h_w1 + h_w0)/2, β = σ_2/σ_1, h_c = h_w (β ≥ 0) or h_w/(1 − β)",
            "k_σ = 16/(√((1 + β)² + 0.112·(1 − β)²) + 1 + β)",
            "λ_p = h_w/(28.1·t_w·√(k_σ)·√(235/f_y))",
            "ρ = 1/(0.243 + λ_p^1.25)^0.9 ≤ 1, h_e = ρ·h_c",
            "β ≥ 0: h_e1 = 2·h_e/(5 − β); β < 0: h_e1 = 0.4·h_e",
            "α = a/h_w1, γ_p = h_w1/h_w0 − 1, χ_tap = 1 − 0.35·α^0.2·γ_p^(2/3)",
            "ω_1 = 0.41 − 0.897·α + 0.363·α² − 0.041·α³, η_s = 1 − ω_1·√(γ_p)",
            "k_τ = 4 + 5.34/α² (α < 1); η_s·(5.34 + 4/α²) (α ≥ 1); 5.34·η_s without stiffeners",
            "λ_s = h_w1/(37·t_w·√(k_τ)·√(235/f_y))",
            "φ_ps = 1/(0.51 + λ_s^3.2)^(1/2.6) ≤ 1",
            "V_d = χ_tap·φ_ps·h_w1·t_w·f_v ≤ h_w0·t_w·f_v",
            "φ_s = 1/(0.738 + λ_s⁶)^(1/3) ≤ 1, N_s = V − 0.9·φ_s·h_w·t_w·f_v",
        ),
        assumptions=(
            "The stiffener force uses the mean depth of the web.",
            "Without stiffeners the length of the panel still enters the taper terms.",
        ),
        limitations=(
            "For portal frame members with an I-section. Members under fatigue loads do not use the strength after buckling.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="GB 51022-2015, Technical code for steel structure of light-weight building with gabled frames (门式刚架轻型房屋钢结构技术规范)",
                publisher="Ministry of Housing and Urban-Rural Development of the PRC",
                url="https://www.yuanlin8.com/guifan/jiegou/45346c56.html",
                license_status="method_cited",
                section="7.1.1 and 7.1.2, formulas (7.1.1-1) to (7.1.1-19), (7.1.2-8), (7.1.2-9)",
                note="Effective width, shear strength of tapered webs, force in the middle stiffener. Method cited; text not reproduced. Text read from yuanlin8.com and the formulas from the images of a public online copy on 2026-12-23.",
            ),
        ),
        related=(
            "mechanical/G-5105",
            "mechanical/G-7201",
            "mechanical/G-6109",
        ),
        formula=_formula,
    )
)
