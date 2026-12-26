"""mechanical/N-9007 — characteristic curve of a cooling tower."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EGG_TOWER_SIZING, missing

CALC_ID = "mechanical/N-9007"


def _formula(v, ctx):
    if v["ratio"] is not None:
        ratio = v["ratio"]
    elif v["water_flow"] is not None and v["air_flow"] is not None:
        ratio = v["water_flow"] / v["air_flow"]
    else:
        raise missing(
            CALC_ID,
            "the new ratio of water to air is missing.",
            "Give the ratio, or both the water flow and the air flow.",
        )
    design, slope = v["design_ratio"], v["slope"]
    coefficient = v["design_characteristic"] / design**slope
    change = (ratio / design) ** slope
    inside = 0.5 * design <= ratio <= 1.5 * design
    if not inside:
        ctx.warn(
            "out_of_fit",
            "The new ratio lies outside half to one and a half times the design ratio, where the report says the fit holds.",
        )
    return {
        "characteristic": coefficient * ratio**slope,
        "coefficient": coefficient,
        "ratio_result": ratio,
        "characteristic_change": change,
        "ratio_change": ratio / design,
        "in_range": 1.0 if inside else 0.0,
        "air_change": design / ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Characteristic curve of a cooling tower: the tower characteristic at another ratio of water to air",
        version="1.0.0",
        summary=(
            "Tower characteristic at a new ratio of water to air from a known design point, with the power law of "
            "the ratio whose slope is about −0.6, the coefficient of the curve and the range of ratios the fit "
            "holds over."
        ),
        keywords=(
            "tower characteristic curve",
            "KaV/L against L/G",
            "cooling tower simulation",
            "off design air flow",
            "power law of the tower characteristic",
            "fan speed change tower",
            "冷却塔特性曲线",
            "气水比幂函数",
            "变工况",
            "特性数",
            "风量变化",
        ),
        inputs=(
            Param(
                "design_characteristic",
                "Tower characteristic KaV/L at the design point.",
                unit="1",
                symbol="M_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "design_ratio",
                "Ratio of water to air (L/G) at the design point.",
                unit="1",
                symbol="λ_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "ratio",
                "Ratio of water to air the tower now runs at. Leave it out and give the two flows instead.",
                unit="1",
                symbol="λ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
                required=False,
            ),
            Param(
                "water_flow",
                "Mass flow of water now, to work the ratio out from the flows.",
                unit="kg/s",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "air_flow",
                "Mass flow of dry air now, to work the ratio out from the flows.",
                unit="kg/s",
                symbol="G",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "slope",
                "Slope of the straight line in the logarithms. The report gives about −0.6 for most conditions; a test of the tower gives a better value.",
                symbol="M",
                hard_min=-1.5,
                hard_max=0.0,
                default=-0.6,
                default_reason="the value the report gives for most conditions",
            ),
        ),
        outputs=(
            Output("characteristic", "Tower characteristic at the new ratio.", "1", "M_e"),
            Output("coefficient", "Coefficient C of the curve: the characteristic at a ratio of 1.", "1", "C"),
            Output("ratio_result", "Ratio of water to air that was used.", "1", "λ"),
            Output("characteristic_change", "New characteristic over the design one.", "1", "r_K"),
            Output("ratio_change", "New ratio over the design one.", "1", "r_λ"),
            Output(
                "in_range",
                (
                    "1 when the new ratio lies between half and one and a half times the design ratio, where the fit "
                    "holds; 0 when it does not."
                ),
                "1",
                "k",
            ),
            Output(
                "air_change", "Air flow now over the air flow at the design point, at the same water flow.", "1", "r_G"
            ),
        ),
        formulas=(
            "KaV/L = C·λ^M",
            "C = (KaV/L)_d/λ_d^M",
            "r_K = (λ/λ_d)^M",
            "the fit holds for 0.5·λ_d ≤ λ ≤ 1.5·λ_d",
        ),
        assumptions=(
            (
                "The fill and the water distribution do not change, so only the ratio of the flows moves the "
                "characteristic."
            ),
            "The slope is the same over the whole range of ratios.",
        ),
        limitations=(
            (
                "The report gives the fit as accurate only between half and one and a half times the design ratio. "
                "Outside that it is extrapolation."
            ),
            (
                "A change of the water temperature on its own does not change the characteristic, but it does change "
                "the approach and the range."
            ),
            (
                "The slope of −0.6 is a value for most towers, not for a particular one. Where a test of the tower is "
                "at hand, fit the slope to it."
            ),
            (
                "The characteristic says what the tower can do; what it really does at new conditions follows from "
                "solving it against the Merkel integral, which mechanical/N-9005 does."
            ),
        ),
        sources=(EGG_TOWER_SIZING,),
        related=(
            "mechanical/N-9002",
            "mechanical/N-9005",
            "mechanical/N-9006",
            "mechanical/N-9004",
        ),
        formula=_formula,
    )
)
