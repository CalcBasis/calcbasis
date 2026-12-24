"""mechanical/R-8004 — Deflection of a precast beam with a topping (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._beam import (
    BARS,
    SCOPE,
    STEEL,
    gb50010,
    modulus_of_concrete,
    strain_factor,
)

CALC_ID = "mechanical/R-8004"


def _formula(v, ctx):
    b, h1, h = v["width"], v["precast_depth"], v["depth"]
    first, second = h1 - v["bar_edge"], h - v["bar_edge"]
    if h1 >= h or first <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: precast_depth must lie between bar_edge and depth.",
            hint="depth includes the topping.",
        )
    wide, thick = b, 0.0
    if v["flange_width"] is not None:
        wide, thick = v["flange_width"], h - h1
        if wide < b:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: flange_width must not be below width.",
                hint="It is the width of the topping that helps.",
            )
    old, new, steel, area = v["precast_concrete"], v["topping_concrete"], v["steel"], v["bars"]
    modulus = STEEL[steel][2]
    early = v["first_moment"]
    quasi = early + v["second_dead_moment"] + v["quasi_factor"] * v["live_moment"]
    stress = early * 1e6 / (0.87 * first * area)
    uneven = strain_factor(old, max(area / (0.5 * b * h1), 0.01), stress)
    ratio1 = modulus / modulus_of_concrete(old) * area / (b * first)
    stiff1 = modulus * area * first**2 / (1.15 * uneven + 0.2 + 6.0 * ratio1)
    gamma = (wide - b) * min(thick, 0.2 * second) / (b * second)
    ratio2 = modulus / modulus_of_concrete(new) * area / (b * second)
    stiff2 = modulus * area * second**2 / (0.7 + 0.6 * h1 / h + 45.0 * ratio2 / (1.0 + 3.5 * gamma))
    growth = 2.0 - 0.4 * min(v["top_bars"] / area, 1.0)
    long = quasi / ((stiff2 / stiff1 - 1.0) * early + growth * quasi) * stiff2
    span = v["span"] * 1e3
    down = v["load_factor"] * quasi * 1e6 * span**2 / long
    result = {
        "deflection": down,
        "span_ratio": span / down,
        "long_stiffness": long / 1e12,
        "precast_stiffness": stiff1 / 1e12,
        "whole_stiffness": stiff2 / 1e12,
        "quasi_moment": quasi,
        "growth_factor": growth,
        "strain_factor": uneven,
        "flange_factor": gamma,
    }
    if v["allowed_deflection"] is not None:
        result["utilization"] = 100.0 * down / v["allowed_deflection"]
        if down > v["allowed_deflection"] * (1.0 + 1e-9):
            ctx.warn(
                "deflection_too_large",
                "The deflection is above the limit. Prop the precast part, make the beam deeper or cast it with a camber.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Deflection of a precast beam with a topping (GB/T 50010)",
        version="1.0.0",
        summary="Stiffness in two stages and long-term deflection of a precast concrete beam with a topping cast on it, to GB/T 50010, H.0.9 and H.0.10.",
        keywords=(
            "precast beam",
            "topping",
            "composite concrete beam",
            "deflection",
            "stiffness",
            "GB/T 50010",
            "叠合梁",
            "叠合板",
            "挠度",
            "短期刚度",
            "长期刚度",
        ),
        inputs=(
            positive("span", "Span of the beam.", "m", "l"),
            positive("width", "Width of the beam.", "mm", "b"),
            positive("precast_depth", "Depth of the precast part.", "mm", "h_1"),
            positive("depth", "Depth with the topping.", "mm", "h"),
            positive(
                "flange_width",
                "Width of the topping that helps (R-1409). Left out: the width of the beam.",
                "mm",
                "b'_f",
                False,
            ),
            positive("bars", "Area of the bottom bars.", "mm**2", "A_s"),
            zero(
                "top_bars", "Area of the bars in the topping at midspan.", "mm**2", "A'_s", "left out, on the safe side"
            ),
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
            Param(
                "topping_concrete",
                "Strength grade of the topping.",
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
            not_negative(
                "second_dead_moment", "Moment of the later dead loads, characteristic values.", "kN*m", "M_2Gk"
            ),
            not_negative("live_moment", "Moment of the live loads in use, characteristic values.", "kN*m", "M_2Qk"),
            Param(
                "quasi_factor",
                "Quasi-permanent factor of the live load.",
                unit="1",
                symbol="ψ_q",
                default=0.5,
                default_reason="a common value; check GB 55001",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "load_factor",
                "Factor S of the deflection S·M·l²/B. 5/48 for an even load on a simple beam.",
                unit="1",
                symbol="S",
                default=0.10416666666666667,
                default_reason="even load on a simple beam",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive(
                "allowed_deflection", "Largest deflection allowed (Table 3.4.3), for a check.", "mm", "f_lim", False
            ),
        ),
        outputs=(
            Output("deflection", "Deflection with the effect of time.", "mm", "f"),
            Output("utilization", "Deflection over the limit.", "percent", "η"),
            Output("span_ratio", "Span over deflection.", "1", "l/f"),
            Output("long_stiffness", "Stiffness with the effect of time.", "MN*m**2", "B"),
            Output("precast_stiffness", "Short-term stiffness of the precast part.", "MN*m**2", "B_s1"),
            Output("whole_stiffness", "Short-term stiffness of the whole beam in the second stage.", "MN*m**2", "B_s2"),
            Output("quasi_moment", "Moment under the quasi-permanent loads.", "kN*m", "M_q"),
            Output("growth_factor", "Factor for the effect of time.", "1", "θ"),
            Output("strain_factor", "Factor for the concrete between the cracks of the precast part.", "1", "ψ"),
            Output("flange_factor", "Factor for the flange.", "1", "γ'_f"),
        ),
        formulas=(
            "B_s1 = E_s·A_s·h_01²/(1.15·ψ + 0.2 + 6·α_E1·ρ_1), ρ_1 = A_s/(b·h_01), α_E1 = E_s/E_c1",
            "B_s2 = E_s·A_s·h_0²/(0.7 + 0.6·h_1/h + 45·α_E·ρ/(1 + 3.5·γ'_f)), ρ = A_s/(b·h_0), α_E = E_s/E_c2",
            "M_q = M_1Gk + M_2Gk + ψ_q·M_2Qk",
            "B = M_q·B_s2/((B_s2/B_s1 - 1)·M_1Gk + θ·M_q)",
            "θ = 2.0 - 0.4·A'_s/A_s ≥ 1.6",
            "γ'_f = (b'_f - b)·h'_f/(b·h_0), h'_f = h - h_1 ≤ 0.2·h_0",
            "f = S·M_q·l²/B",
        ),
        assumptions=(
            "The precast part stands without props while the topping hardens.",
            "The largest moment sets the stiffness of the whole span.",
        ),
        limitations=(
            SCOPE,
            "For ordinary bars and moments that pull the bottom. Over supports B_s2 follows 7.2.3 (H.0.11).",
            "A prestressed precast part uses H.0.9-2 and H.0.10-2.",
            "For slabs take a strip 1000 mm wide.",
        ),
        sources=(
            gb50010("H.0.9, H.0.10", "Stiffness of beams with a topping."),
            gb50010("7.2.3, 7.2.5", "Stiffness of the precast part and the effect of time."),
        ),
        related=(
            "mechanical/R-8001",
            "mechanical/R-8003",
            "mechanical/R-2403",
        ),
        formula=_formula,
    )
)
