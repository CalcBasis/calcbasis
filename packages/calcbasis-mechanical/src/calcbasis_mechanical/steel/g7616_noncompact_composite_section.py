"""mechanical/G-7616 — noncompact composite sections in positive bending, AASHTO LRFD 6.10.7.2 in the FHWA handbook."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7616"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    stages = [v["steel_moment"], v["long_term_moment"], v["live_moment"]]
    stress = {}
    for side in ("top", "bottom"):
        moduli = [v[f"{side}_modulus_steel"], v[f"{side}_modulus_long"], v[f"{side}_modulus_short"]]
        stress[side] = sum(m * 1000.0 / s for m, s in zip(stages, moduli, strict=True))
    phi, rh = v["bending_factor"], v["hybrid_factor"]
    top_limit = phi * v["load_shedding_factor"] * rh * v["top_yield_strength"]
    bottom_limit = phi * rh * v["bottom_yield_strength"]
    lateral = v["lateral_stress"]
    ratios = [stress["top"] / top_limit, (stress["bottom"] + lateral / 3.0) / bottom_limit]
    out = {
        "top_stress": stress["top"],
        "bottom_stress": stress["bottom"],
        "top_resistance": top_limit,
        "bottom_resistance": bottom_limit,
        "top_ratio": ratios[0],
        "bottom_ratio": ratios[1],
    }
    if lateral > 0.6 * v["bottom_yield_strength"]:
        ctx.warn("lateral_stress", "The lateral bending stress is above 0.6 times the yield strength.")
    if v["plastic_axis_depth"] is not None or v["total_depth"] is not None:
        if v["plastic_axis_depth"] is None or v["total_depth"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the ductility check needs plastic_axis_depth and total_depth. No result is returned.",
                hint="Enter both depths, or leave both out.",
            )
        out["ductility_ratio"] = v["plastic_axis_depth"] / v["total_depth"] / 0.42
        ratios.append(out["ductility_ratio"])
        if out["ductility_ratio"] > 1.0:
            ctx.warn("ductility", "D_p is above 0.42 times D_t: the deck may crush first.")
    if v["deck_stress"] is not None:
        if v["concrete_strength"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the deck check needs concrete_strength. No result is returned.",
                hint="Enter f'_c of the deck.",
            )
        out["deck_ratio"] = v["deck_stress"] / (0.6 * v["concrete_strength"])
        ratios.append(out["deck_ratio"])
        if out["deck_ratio"] > 1.0:
            ctx.warn("deck_stress", "The deck stress is above 0.6 times the concrete strength.")
    out["utilisation"] = max(ratios)
    if max(ratios[:2]) > 1.0:
        ctx.warn("overstressed", "A flange stress is above its resistance.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Noncompact composite bridge girder in positive bending (AASHTO LRFD)",
        version="1.0.0",
        summary="Strength check with elastic flange stresses summed over the construction stages, with lateral bending in the bottom flange, the ductility limit and the deck stress. For sections that are not compact.",
        keywords=(
            "noncompact composite section positive flexure AASHTO",
            "6.10.7.2 flange stress resistance F_nc F_nt",
            "curved girder composite section strength limit state stress",
            "ductility D_p/D_t 0.42 composite girder",
            "非紧凑 组合截面 正弯矩 钢桥",
            "钢混组合梁 翼缘应力 强度极限状态",
            "曲线梁桥 组合截面 正弯矩 承载力",
        ),
        inputs=(
            Param(
                "steel_moment",
                "Factored moment on the bare steel section (DC1).",
                unit="kN*m",
                symbol="M_D1",
                default=0.0,
                default_reason="No moment in this stage.",
                hard_min=0.0,
            ),
            Param(
                "long_term_moment",
                "Factored moment on the long-term composite section (DC2 and DW).",
                unit="kN*m",
                symbol="M_D2",
                default=0.0,
                default_reason="No moment in this stage.",
                hard_min=0.0,
            ),
            Param(
                "live_moment",
                "Factored live load moment on the short-term composite section.",
                unit="kN*m",
                symbol="M_LL",
                **_POS,
            ),
            Param(
                "top_modulus_steel",
                "Section modulus for the top flange, bare steel section.",
                unit="cm^3",
                symbol="S_t,NC",
                **_POS,
            ),
            Param(
                "top_modulus_long",
                "Section modulus for the top flange, long-term composite section (3n).",
                unit="cm^3",
                symbol="S_t,LT",
                **_POS,
            ),
            Param(
                "top_modulus_short",
                "Section modulus for the top flange, short-term composite section (n).",
                unit="cm^3",
                symbol="S_t,ST",
                **_POS,
            ),
            Param(
                "bottom_modulus_steel",
                "Section modulus for the bottom flange, bare steel section.",
                unit="cm^3",
                symbol="S_b,NC",
                **_POS,
            ),
            Param(
                "bottom_modulus_long",
                "Section modulus for the bottom flange, long-term composite section (3n).",
                unit="cm^3",
                symbol="S_b,LT",
                **_POS,
            ),
            Param(
                "bottom_modulus_short",
                "Section modulus for the bottom flange, short-term composite section (n).",
                unit="cm^3",
                symbol="S_b,ST",
                **_POS,
            ),
            Param("top_yield_strength", "Yield strength of the top flange.", unit="MPa", symbol="F_yc", **_POS),
            Param("bottom_yield_strength", "Yield strength of the bottom flange.", unit="MPa", symbol="F_yt", **_POS),
            Param(
                "lateral_stress",
                "Factored lateral bending stress of the bottom flange.",
                unit="MPa",
                symbol="f_l",
                default=0.0,
                default_reason="Straight girder without lateral load.",
                hard_min=0.0,
            ),
            Param(
                "load_shedding_factor",
                "Web load-shedding factor.",
                unit="1",
                symbol="R_b",
                default=1.0,
                default_reason="Web within the limits for composite sections.",
                hard_max=1.0,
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
                "plastic_axis_depth",
                "Distance from the top of the deck to the plastic neutral axis.",
                unit="mm",
                symbol="D_p",
                required=False,
                **_POS,
            ),
            Param(
                "total_depth", "Total depth of the composite section.", unit="mm", symbol="D_t", required=False, **_POS
            ),
            Param(
                "deck_stress",
                "Factored longitudinal compressive stress in the deck.",
                unit="MPa",
                symbol="f_c",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "concrete_strength",
                "Compressive strength of the deck concrete.",
                unit="MPa",
                symbol="f'_c",
                required=False,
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
            Output("utilisation", "Largest ratio.", "1", "U"),
            Output("top_ratio", "Top flange stress over its resistance.", "1", "U_t"),
            Output(
                "bottom_ratio",
                "Bottom flange stress with one third of the lateral stress over its resistance.",
                "1",
                "U_b",
            ),
            Output("ductility_ratio", "D_p over 0.42·D_t.", "1", "U_d"),
            Output("deck_ratio", "Deck stress over 0.6 times the concrete strength.", "1", "U_c"),
            Output("top_stress", "Stress in the top flange.", "MPa", "f_bu,t", intermediate=True),
            Output("bottom_stress", "Stress in the bottom flange.", "MPa", "f_bu,b", intermediate=True),
            Output("top_resistance", "Design resistance of the top flange.", "MPa", "φ_f·F_nc", intermediate=True),
            Output(
                "bottom_resistance", "Design resistance of the bottom flange.", "MPa", "φ_f·F_nt", intermediate=True
            ),
        ),
        formulas=(
            "f_bu = M_D1/S_NC + M_D2/S_LT + M_LL/S_ST, for each flange",
            "Top flange: f_bu,t ≤ φ_f·F_nc, F_nc = R_b·R_h·F_yc",
            "Bottom flange: f_bu,b + f_l/3 ≤ φ_f·F_nt, F_nt = R_h·F_yt",
            "f_l ≤ 0.6·F_yt",
            "D_p ≤ 0.42·D_t",
            "f_c ≤ 0.6·f'_c",
        ),
        assumptions=(
            "The deck has hardened and holds the top flange, so lateral bending counts only in the bottom flange.",
            "The deck acts elastically. The moments are factored.",
        ),
        limitations=(
            "Shear and fatigue must be checked separately. See mechanical/G-7182 and mechanical/G-7195.",
            "For compact sections of straight bridges, mechanical/G-7188 gives more.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(fhwa("behavior", "5.3.3, 5.3.4 and 5.3.7 (equations 5.3.4-1 and 5.3.4-2)"),),
        related=(
            "mechanical/G-7188",
            "mechanical/G-7194",
            "mechanical/G-7185",
        ),
        formula=_formula,
    )
)
