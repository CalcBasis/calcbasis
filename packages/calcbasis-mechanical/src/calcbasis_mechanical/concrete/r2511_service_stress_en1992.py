"""mechanical/R-2511 — Stresses of a beam under service loads (EN 1992-1-1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._abroad import (
    BAR_STRENGTH,
    CYLINDER,
    ES,
    SCOPE_EN,
    TEE_WIDTHS,
    beam_section,
    check_range,
    cracked_section,
    en1992,
    en_modulus,
)

CALC_ID = "mechanical/R-2511"


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("en1992", f, fy, CALC_ID)
    s = beam_section(v, CALC_ID)
    ratio = ES * (1.0 + v["creep_coefficient"]) / en_modulus(f)
    x, inertia = cracked_section(s, ratio)
    unit = 1e6 / inertia
    moment, lasting = v["moment"], v["lasting_moment"]
    if lasting is not None and lasting > moment:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: lasting_moment must not be above moment.",
            hint="The quasi-permanent moment is a part of the characteristic one.",
        )
    concrete, steel = moment * unit * x, ratio * moment * unit * (s.depth - x)
    limit = (0.8 if v["cause"] == "load" else 1.0) * fy
    result = {
        "concrete_stress": concrete,
        "concrete_limit": 0.6 * f,
        "concrete_utilization": 100.0 * concrete / (0.6 * f),
        "steel_stress": steel,
        "steel_limit": limit,
        "steel_utilization": 100.0 * steel / limit,
        "neutral_axis": x,
        "modular_ratio": ratio,
        "inertia": inertia,
    }
    if concrete > 0.6 * f * (1.0 + 1e-9):
        ctx.warn(
            "concrete_stress_high",
            "The concrete stress is above 0.6·f_ck. In places with salt or frost it needs more cover, links in the pressed zone or a deeper beam.",
        )
    if steel > limit * (1.0 + 1e-9):
        ctx.warn(
            "steel_stress_high",
            "The steel stress is above its limit. Expect wide cracks and lasting sag. Use more steel.",
        )
    if s.top > 0.0:
        result["top_steel_stress"] = ratio * moment * unit * (x - s.top_cover)
    if lasting is not None:
        result["lasting_stress"] = lasting * unit * x
        result["lasting_limit"] = 0.45 * f
        if result["lasting_stress"] > 0.45 * f * (1.0 + 1e-9):
            ctx.warn(
                "more_creep",
                "The lasting stress is above 0.45·f_ck, so the creep grows faster than the stress. Use non-linear creep by 3.1.4 (4).",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Stresses of a beam under service loads (EN 1992-1-1)",
        version="1.0.0",
        summary="Stress of the concrete and of the bars in a cracked rectangular or T-shaped beam, against the limits of EN 1992-1-1, 7.2.",
        keywords=(
            "stress limitation",
            "serviceability",
            "cracked section",
            "elastic stress",
            "modular ratio",
            "EN 1992",
            "Eurocode 2",
            "应力限值",
            "开裂截面应力",
            "使用阶段应力",
        ),
        inputs=(
            positive("moment", "Moment under the characteristic service load.", "kN*m", "M_k"),
            positive("lasting_moment", "Part of it under the quasi-permanent load.", "kN*m", "M_qp", False),
            positive("width", "Width of the web, or of a rectangular section.", "mm", "b_w"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive("effective_depth", "Depth from the compressed edge to the centre of the tension bars.", "mm", "d"),
            positive("steel_area", "Area of the tension steel.", "mm**2", "A_s"),
            *TEE_WIDTHS,
            zero(
                "compression_steel", "Area of steel near the compressed edge.", "mm**2", "A_s2", "no compression steel"
            ),
            positive(
                "compression_cover",
                "Distance from the compressed edge to the centre of this steel.",
                "mm",
                "d_2",
                False,
            ),
            CYLINDER,
            BAR_STRENGTH,
            zero(
                "creep_coefficient",
                "Creep coefficient of the concrete for this load, about 2 in dry rooms.",
                "1",
                "φ_c",
                "no creep, which gives the highest concrete stress",
            ),
            Param(
                "cause",
                "load: the steel stress comes from loads. imposed: it comes from an imposed movement, such as a support that settles.",
                kind="choice",
                choices=("load", "imposed"),
                default="load",
                default_reason="normal loads",
            ),
        ),
        outputs=(
            Output("concrete_stress", "Stress at the compressed edge.", "MPa", "σ_c"),
            Output("concrete_limit", "Limit of this stress in places with salt or frost.", "MPa", "σ_c1"),
            Output("concrete_utilization", "Concrete stress over its limit.", "percent", "η_c"),
            Output("steel_stress", "Stress of the tension bars.", "MPa", "σ_s"),
            Output("steel_limit", "Limit of the steel stress.", "MPa", "σ_s1"),
            Output("steel_utilization", "Steel stress over its limit.", "percent", "η_s"),
            Output("lasting_stress", "Concrete stress under the quasi-permanent load.", "MPa", "σ_qp"),
            Output("lasting_limit", "Limit for creep that grows with the stress.", "MPa", "σ_c2"),
            Output("top_steel_stress", "Stress of the compression steel, tension negative.", "MPa", "σ_s2"),
            Output("neutral_axis", "Depth of the neutral axis.", "mm", "x"),
            Output("modular_ratio", "Ratio of the moduli of steel and concrete, with creep.", "1", "α_e"),
            Output("inertia", "Second moment of area of the cracked section, in concrete.", "mm**4", "I"),
        ),
        formulas=(
            "α_e = E_s·(1 + φ_c)/E_cm, E_cm = 22000·[(f_ck + 8)/10]^0.3, E_s = 200000 MPa",
            "b_f·x²/2 − (b_f − b_w)·t²/2 + (α_e − 1)·A_s2·(x − d_2) = α_e·A_s·(d − x), t = max(x − h_f, 0)",
            "I = b_f·x³/3 − (b_f − b_w)·t³/3 + (α_e − 1)·A_s2·(x − d_2)² + α_e·A_s·(d − x)²",
            "σ_c = M_k·x/I, σ_qp = M_qp·x/I",
            "σ_s = α_e·M_k·(d − x)/I, σ_s2 = α_e·M_k·(x − d_2)/I",
            "σ_c1 = 0.6·f_ck, σ_c2 = 0.45·f_ck, η_c = σ_c/σ_c1",
            "σ_s1 = 0.8·f_yk for loads, 1.0·f_yk for imposed movements, η_s = σ_s/σ_s1",
        ),
        assumptions=(
            "Plane sections stay plane, both materials are elastic, and the concrete takes no tension.",
            "Without a flange b_f = b_w. For d_2 above x, α_e counts in place of α_e − 1.",
        ),
        limitations=(
            SCOPE_EN,
            "For bending without axial force.",
            "The limit 0.6·f_ck is for places with salt or frost (classes XD, XS and XF).",
            "Creep moves stress from the concrete to the bars. Check the concrete without creep and the steel with it.",
        ),
        sources=(
            en1992("7.2", "Limits of the stresses."),
            en1992("3.1.3", "Modulus of the concrete, Table 3.1."),
        ),
        related=(
            "mechanical/R-2509",
            "mechanical/R-2513",
            "mechanical/R-2501",
        ),
        formula=_formula,
    )
)
