"""mechanical/G-7194 — flange stresses of a composite girder built in stages and the Service II check, AASHTO LRFD 6.10.4.2."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7194"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    stages = (
        ("steel", v["steel_moment"]),
        ("long_term", v["long_term_moment"]),
        ("short_term", v["live_factor"] * v["live_moment"]),
    )
    total = sum(moment for _, moment in stages)
    out, stress = {}, {}
    for flange in ("top", "bottom"):
        parts = {name: moment * 1000.0 / v[f"{name}_{flange}_modulus"] for name, moment in stages}
        stress[flange] = sum(parts.values())
        out[f"{flange}_steel_part"] = parts["steel"]
        out[f"{flange}_long_term_part"] = parts["long_term"]
        out[f"{flange}_live_part"] = parts["short_term"]
    top_limit = 0.95 * v["hybrid_factor"] * v["top_yield_strength"]
    bottom_limit = 0.95 * v["hybrid_factor"] * v["bottom_yield_strength"]
    bottom = abs(stress["bottom"]) + 0.5 * v["lateral_stress"]
    ratios = [abs(stress["top"]) / top_limit, bottom / bottom_limit]
    if v["web_buckling_stress"] is not None:
        compression = abs(stress["top"] if total >= 0.0 else stress["bottom"])
        out["web_buckling_ratio"] = compression / v["web_buckling_stress"]
        ratios.append(out["web_buckling_ratio"])
    elif total < 0.0:
        ctx.warn("web_not_checked", "In negative bending the compression flange stress must also stay below F_crw.")
    out |= {
        "utilisation": max(ratios),
        "top_stress": abs(stress["top"]),
        "bottom_stress": abs(stress["bottom"]),
        "top_limit": top_limit,
        "bottom_limit": bottom_limit,
    }
    if out["utilisation"] > 1.0:
        ctx.warn("overstressed", "A Service II stress limit is exceeded: permanent deflection may occur.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Service II stresses of a composite bridge girder built in stages (AASHTO LRFD)",
        version="1.0.0",
        summary="Flange stresses of a composite steel girder from loads on the bare steel, the long-term and the short-term section, with the Service II limits against permanent deformation.",
        keywords=(
            "Service II flange stress composite girder",
            "permanent deformation steel girder bridge 6.10.4.2",
            "noncomposite long-term short-term section stresses",
            "staged construction composite girder stress",
            "钢混组合梁 分阶段 应力 使用极限状态",
            "Service II 翼缘应力 永久变形",
            "施工阶段 长期 短期 截面 应力叠加",
        ),
        inputs=(
            Param(
                "steel_moment",
                "Moment on the bare steel girder. Negative moments get a minus sign.",
                unit="kN*m",
                symbol="M_D1",
            ),
            Param(
                "long_term_moment",
                "Moment from permanent loads on the composite section.",
                unit="kN*m",
                symbol="M_D2",
                default=0.0,
                default_reason="No permanent load after the deck.",
            ),
            Param(
                "live_moment",
                "Unfactored live load moment, with the dynamic load allowance.",
                unit="kN*m",
                symbol="M_LL",
            ),
            Param(
                "steel_top_modulus",
                "Section modulus for the top flange, steel girder alone.",
                unit="cm^3",
                symbol="S_NC,t",
                **_POS,
            ),
            Param(
                "steel_bottom_modulus",
                "Section modulus for the bottom flange, steel girder alone.",
                unit="cm^3",
                symbol="S_NC,b",
                **_POS,
            ),
            Param(
                "long_term_top_modulus",
                "Section modulus for the top flange, long-term composite section.",
                unit="cm^3",
                symbol="S_LT,t",
                **_POS,
            ),
            Param(
                "long_term_bottom_modulus",
                "Section modulus for the bottom flange, long-term composite section.",
                unit="cm^3",
                symbol="S_LT,b",
                **_POS,
            ),
            Param(
                "short_term_top_modulus",
                "Section modulus for the top flange, short-term composite section.",
                unit="cm^3",
                symbol="S_ST,t",
                **_POS,
            ),
            Param(
                "short_term_bottom_modulus",
                "Section modulus for the bottom flange, short-term composite section.",
                unit="cm^3",
                symbol="S_ST,b",
                **_POS,
            ),
            Param("top_yield_strength", "Yield strength of the top flange.", unit="MPa", symbol="F_yt", **_POS),
            Param("bottom_yield_strength", "Yield strength of the bottom flange.", unit="MPa", symbol="F_yb", **_POS),
            Param(
                "lateral_stress",
                "Service II lateral bending stress in the bottom flange.",
                unit="MPa",
                symbol="f_l",
                default=0.0,
                default_reason="Straight bridge with cross-frames in line.",
                hard_min=0.0,
            ),
            Param(
                "web_buckling_stress",
                "Web bend-buckling stress, such as from mechanical/G-7184. Leave it out for positive bending with D/t_w up to 150.",
                unit="MPa",
                symbol="F_crw",
                required=False,
                **_POS,
            ),
            Param(
                "hybrid_factor",
                "Hybrid factor.",
                unit="1",
                symbol="R_h",
                default=1.0,
                default_reason="Same strength in web and flanges.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "live_factor",
                "Live load factor.",
                unit="1",
                symbol="γ_L",
                default=1.3,
                default_reason="Service II.",
                hard_max=3.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("utilisation", "Largest ratio of stress to limit.", "1", "U"),
            Output("top_stress", "Stress in the top flange.", "MPa", "f_t"),
            Output("bottom_stress", "Stress in the bottom flange, without lateral bending.", "MPa", "f_b"),
            Output("top_limit", "Stress limit of the top flange.", "MPa", "f_t,lim"),
            Output("bottom_limit", "Stress limit of the bottom flange.", "MPa", "f_b,lim"),
            Output("web_buckling_ratio", "Compression flange stress over the web bend-buckling stress.", "1", "U_w"),
            Output(
                "top_steel_part",
                "Part of the top flange stress from loads on the steel girder.",
                "MPa",
                "f_t1",
                intermediate=True,
            ),
            Output(
                "top_long_term_part",
                "Part of the top flange stress from long-term loads.",
                "MPa",
                "f_t2",
                intermediate=True,
            ),
            Output(
                "top_live_part",
                "Part of the top flange stress from the factored live load.",
                "MPa",
                "f_t3",
                intermediate=True,
            ),
            Output(
                "bottom_steel_part",
                "Part of the bottom flange stress from loads on the steel girder.",
                "MPa",
                "f_b1",
                intermediate=True,
            ),
            Output(
                "bottom_long_term_part",
                "Part of the bottom flange stress from long-term loads.",
                "MPa",
                "f_b2",
                intermediate=True,
            ),
            Output(
                "bottom_live_part",
                "Part of the bottom flange stress from the factored live load.",
                "MPa",
                "f_b3",
                intermediate=True,
            ),
        ),
        formulas=(
            "f = M_D1/S_NC + M_D2/S_LT + γ_L·M_LL/S_ST",
            "Top flange: f_t ≤ 0.95·R_h·F_yt",
            "Bottom flange: f_b + f_l/2 ≤ 0.95·R_h·F_yb",
            "Compression flange: f_c ≤ F_crw",
        ),
        assumptions=(
            "The girder is not propped during deck casting.",
            "Permanent loads have a load factor of 1.",
            "The top flange is held by the deck, so its lateral bending is left out.",
        ),
        limitations=(
            "Elastic deflections and cracking of the deck are separate checks.",
            "The section moduli must match the sign of the moment: in negative bending the deck may only count when the standard allows it.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa("i_girder", "10.2.2.2 (AASHTO LRFD 6.10.4.2)"),
            fhwa("straight_tub", "8.4.2 (Service II check of a tub girder)"),
        ),
        related=(
            "mechanical/G-7188",
            "mechanical/G-7184",
            "mechanical/G-7190",
        ),
        formula=_formula,
    )
)
