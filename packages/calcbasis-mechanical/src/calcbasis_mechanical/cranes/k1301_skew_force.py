"""mechanical/K-1301 — side force on crane wheels from skewing (IS 807)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import INDIAN, is807, positive

CALC_ID = "mechanical/K-1301"
# Straight line of figure 5, read at (2.3; 0.034) and (8; 0.15).
LOW, HIGH = 2.3, 8.7
SLOPE = (0.15 - 0.034) / (8.0 - 2.3)


def side_factor(ratio: float) -> float:
    return 0.15 + SLOPE * (max(ratio, LOW) - 8.0)


def _formula(v, ctx):
    wheels = int(v["wheels_per_rail"])
    if wheels % 2:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: wheels_per_rail must be even.", hint="Count all wheels on one rail."
        )
    base = v["outer_distance"]
    if v["guide_rollers"] == "no" and wheels > 8:
        inner = v["second_distance"]
        if inner is None or inner >= base:
            raise CalcError(
                "missing_input" if inner is None else "invalid_value",
                f"{CALC_ID}: more than 8 wheels on a rail need the distance of the second wheels from the ends.",
                hint="Give second_distance, smaller than outer_distance.",
            )
        base = inner
    ratio = v["span"] / base
    if ratio > HIGH:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: span over wheel base is {ratio:.3g}; the chart of IS 807 ends at {HIGH}.",
            hint="Use a longer wheel base. IS 807 asks for at least one seventh to one sixth of the span.",
        )
    if ratio < LOW:
        ctx.warn("below_chart", f"The chart starts at {LOW}. Its first value is used, which is on the safe side.")
    factor = side_factor(ratio)
    return {
        "side_force": factor * v["wheel_load"],
        "side_factor": factor,
        "ratio": ratio,
        "effective_base": base,
        "couple": factor * v["wheel_load"] * base,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Side force on crane wheels from skewing",
        version="1.0.0",
        summary="Horizontal force across the rail on a wheel of a bridge or gantry crane that runs skew, from the ratio of span to effective wheel base, by IS 807.",
        keywords=(
            "crane skewing force",
            "crane crabbing lateral wheel force",
            "span to wheelbase ratio crane",
            "transverse reaction due to rolling action",
            "IS 807",
            "起重机偏斜侧向力",
            "水平侧向力",
            "跨度与轴距比",
        ),
        inputs=(
            positive("span", "Span of the crane, rail to rail.", "m", "l"),
            positive(
                "outer_distance",
                "Distance of the outer wheels on one rail, or of the outer guide rollers.",
                "m",
                "a_o",
            ),
            positive("wheel_load", "Vertical load of the wheel.", "kN", "R"),
            Param(
                "wheels_per_rail",
                "Wheels on one rail.",
                symbol="n",
                default=2,
                default_reason="usual four-wheel crane",
                hard_min=2,
                hard_max=64,
                whole=True,
            ),
            positive(
                "second_distance",
                "Distance of the second wheels from both ends, for more than 8 wheels on a rail.",
                "m",
                "a_s",
                required=False,
            ),
            Param(
                "guide_rollers",
                "Do horizontal rollers guide the crane? Then the distance of the rollers counts.",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="guided by wheel flanges",
            ),
        ),
        outputs=(
            Output("side_force", "Side force on the wheel.", "kN", "S_F"),
            Output("side_factor", "Side force over wheel load.", "1", "λ"),
            Output("ratio", "Span over effective wheel base.", "1", "l/a"),
            Output("effective_base", "Effective wheel base.", "m", "a"),
            Output("couple", "Couple of the two side forces on one rail.", "kN*m", "M_h"),
        ),
        formulas=(
            "a = a_o, for more than 8 wheels on a rail without guide rollers a = a_s",
            "λ = 0.15 + 0.02035·(l/a − 8) for 2.3 ≤ l/a ≤ 8.7; λ = 0.034 below",
            "S_F = λ·R, M_h = S_F·a",
        ),
        assumptions=("The side forces act at the first and the last wheel of a rail, in opposite directions.",),
        limitations=(
            INDIAN + " For runway beams to European or Chinese rules use the pages on crane runways.",
            "The factor was read from a small printed chart. The reading is good to about 0.003.",
            "Forces from starting and braking the trolley and the crane are separate.",
        ),
        sources=(is807("6.1.3.4, figures 5 and 6", "Side force factor and effective wheel base."),),
        related=("mechanical/G-8203", "mechanical/G-8204", "mechanical/K-3305"),
        formula=_formula,
    )
)
