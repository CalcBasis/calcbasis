"""mechanical/R-8003 — Crack width of a precast beam with a topping (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    CONCRETE,
    SCOPE,
    STEEL,
    gb50010,
    limit_depth,
    stress_block,
)
from .r8001_topped_beam_two_stages import _strength

CALC_ID = "mechanical/R-8003"


def _formula(v, ctx):
    b, h1, h = v["width"], v["precast_depth"], v["depth"]
    first, second = h1 - v["bar_edge"], h - v["bar_edge"]
    if h1 >= h or first <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: precast_depth must lie between bar_edge and depth.",
            hint="depth includes the topping.",
        )
    old, steel, area = v["precast_concrete"], v["steel"], v["bars"]
    _, fy, modulus = STEEL[steel]
    m1, _, capped = _strength(
        area, fy, stress_block(old)[0] * CONCRETE[old][0], b, b, h1, first, limit_depth(old, steel)
    )
    m1 /= 1e6
    early, late = v["first_moment"], v["second_moment"]
    part = early * 1e6 / (0.87 * area * first)
    share = 1.0 if early < 0.35 * m1 else 0.5 * (1.0 + h1 / h)
    added = share * late * 1e6 / (0.87 * area * second)
    total = part + added
    ratio1, ratio2 = max(area / (0.5 * b * h1), 0.01), max(area / (0.5 * b * h), 0.01)
    uneven = 1.0
    if v["repeated_load"] == "no":
        uneven = min(max(1.1 - 0.65 * CONCRETE[old][2] / (ratio1 * part + ratio2 * added), 0.2), 1.0)
    cover = min(max(v["cover"], 20.0), 65.0)
    bond = 0.7 if steel == "HPB300" else 1.0
    crack = 2.0 * uneven * total / modulus * (1.9 * cover + 0.08 * v["bar_diameter"] / bond / ratio1)
    if cover != v["cover"]:
        ctx.warn("cover_limited", "The formula uses a cover between 20 and 65 mm, so it does not follow your cover.")
    if early > m1 * (1.0 + 1e-9):
        ctx.warn("first_stage", "The precast part alone is too weak for its own load. Prop it or add steel.")
    if total > 0.9 * fy * (1.0 + 1e-9):
        ctx.warn("steel_stress", "The steel stress in use is above 0.9·f_y. Prop the precast part, or add steel.")
    if crack > v["allowed_width"] * (1.0 + 1e-9):
        ctx.warn(
            "crack_too_wide",
            f"The crack width of {crack:.3g} mm is above the limit of {v['allowed_width']:.3g} mm. Use more or thinner bars.",
        )
    return {
        "crack_width": crack,
        "utilization": 100.0 * crack / v["allowed_width"],
        "steel_stress": total,
        "stress_utilization": 100.0 * total / (0.9 * fy),
        "first_stress": part,
        "added_stress": added,
        "share_factor": share,
        "strain_factor": uneven,
        "precast_ratio": 100.0 * ratio1,
        "whole_ratio": 100.0 * ratio2,
        "precast_strength": m1,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Crack width of a precast beam with a topping (GB/T 50010)",
        version="1.0.0",
        summary="Steel stress and largest crack width of a precast concrete beam that gets a concrete topping without props, to GB/T 50010, H.0.7 and H.0.8.",
        keywords=(
            "precast beam",
            "topping",
            "composite concrete beam",
            "crack width",
            "steel stress",
            "GB/T 50010",
            "叠合梁",
            "叠合板",
            "裂缝宽度",
            "钢筋应力",
            "二阶段受力",
        ),
        inputs=(
            positive("width", "Width of the beam.", "mm", "b"),
            positive("precast_depth", "Depth of the precast part.", "mm", "h_1"),
            positive("depth", "Depth with the topping.", "mm", "h"),
            positive("bars", "Area of the bottom bars.", "mm**2", "A_s"),
            positive("bar_diameter", "Diameter of these bars. For a mix, the equivalent diameter.", "mm", "d"),
            positive("cover", "Clear cover of these bars.", "mm", "c"),
            Param(
                "bar_edge",
                "From the bottom to the centre of the bars.",
                unit="mm",
                symbol="a_s",
                default=40.0,
                default_reason="one layer of bars with stirrups",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "precast_concrete",
                "Strength grade of the precast part.",
                kind="choice",
                choices=("C20", "C25", "C30", "C35", "C40", "C45", "C50", "C55", "C60"),
            ),
            BARS,
            positive(
                "first_moment",
                "Moment of the weight of the precast part and the topping on the precast part, characteristic values.",
                "kN*m",
                "M_1Gk",
            ),
            positive(
                "second_moment", "Moment of the later loads on the whole beam, quasi-permanent values.", "kN*m", "M_2q"
            ),
            Param(
                "repeated_load",
                "Does the beam carry repeated loads directly, such as crane loads?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="loads that stay in place",
            ),
            Param(
                "allowed_width",
                "Largest crack width allowed (Table 3.4.5).",
                unit="mm",
                symbol="w_lim",
                default=0.3,
                default_reason="dry rooms, class 1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("crack_width", "Largest crack width, with the effect of time.", "mm", "w_max"),
            Output("utilization", "Crack width over the limit.", "percent", "η"),
            Output("steel_stress", "Stress of the bars.", "MPa", "σ_sq"),
            Output("stress_utilization", "Stress over the limit 0.9·f_y.", "percent", "η_s"),
            Output("first_stress", "Stress from the first stage.", "MPa", "σ_s1k"),
            Output("added_stress", "Stress from the later loads.", "MPa", "σ_s2q"),
            Output("share_factor", "Factor for the pressed topping.", "1", "k"),
            Output("strain_factor", "Factor for the concrete between the cracks.", "1", "ψ"),
            Output("precast_ratio", "Bars over the tension area of the precast part.", "percent", "ρ_te1"),
            Output("whole_ratio", "Bars over the tension area of the whole beam.", "percent", "ρ_te"),
            Output("precast_strength", "Bending strength of the precast part.", "kN*m", "M_1u"),
        ),
        formulas=(
            "σ_sq = σ_s1k + σ_s2q ≤ 0.9·f_y",
            "σ_s1k = M_1Gk/(0.87·A_s·h_01), σ_s2q = k·M_2q/(0.87·A_s·h_0)",
            "k = 0.5·(1 + h_1/h), or 1.0 if M_1Gk < 0.35·M_1u",
            "ρ_te1 = A_s/(0.5·b·h_1) ≥ 0.01, ρ_te = A_s/(0.5·b·h) ≥ 0.01",
            "ψ = 1.1 - 0.65·f_tk1/(ρ_te1·σ_s1k + ρ_te·σ_s2q), from 0.2 to 1.0",
            "w_max = 2·ψ·σ_sq/E_s·(1.9·c + 0.08·d/(ν·ρ_te1))",
        ),
        assumptions=(
            "The precast part stands without props while the topping hardens.",
            "Rectangular section in the tension zone. ν = 1.0 for ribbed bars, 0.7 for HPB300.",
        ),
        limitations=(
            SCOPE,
            "For ordinary bars. A prestressed precast part uses the factor 1.6 and characteristic loads (H.0.8-3).",
            "With enough props the beam works as one piece; use C-1414.",
            "For slabs take a strip 1000 mm wide.",
        ),
        sources=(
            gb50010("H.0.7, H.0.8", "Steel stress and crack width of beams with a topping."),
            gb50010("7.1.2", "Limits of the factors."),
        ),
        related=(
            "mechanical/R-8001",
            "mechanical/R-8004",
            "mechanical/C-1414",
        ),
        formula=_formula,
    )
)
