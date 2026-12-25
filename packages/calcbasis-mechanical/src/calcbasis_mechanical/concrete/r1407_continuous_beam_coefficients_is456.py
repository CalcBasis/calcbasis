"""mechanical/R-1407 — Moments and shear of continuous beams by coefficients (IS 456)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    SCOPE_IS,
    is456,
)

CALC_ID = "mechanical/R-1407"


def _formula(v, ctx):
    fixed, live, span, spans = v["fixed_load"], v["live_load"], v["span"], int(v["spans"])
    short = span if v["shortest_span"] is None else v["shortest_span"]
    if short > span * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: shortest_span must not be above span.",
            hint="span is the longest span of the beam.",
        )
    if short < 0.85 * span * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the coefficients need spans that differ by at most 15 % of the longest.",
            hint="Analyse the beam as a frame or a continuous beam.",
        )
    dead, moving = fixed * span, live * span

    def moment(one, two):
        return (dead / one + moving / two) * span

    masonry = v["end_support"] == "masonry"
    result = {
        "end_span_moment": moment(12.0, 10.0),
        "first_support_moment": -moment(10.0, 9.0),
        "inner_span_moment": moment(16.0, 12.0),
        "end_shear": (0.45 if masonry else 0.4) * dead + (0.5 if masonry else 0.45) * moving,
        "first_support_shear_outer": 0.6 * dead + 0.6 * moving,
        "first_support_shear_inner": 0.55 * dead + 0.6 * moving,
    }
    if spans > 3:
        result["inner_support_moment"] = -moment(12.0, 9.0)
        result["inner_support_shear"] = 0.5 * dead + 0.6 * moving
    if masonry:
        result["end_support_moment"] = -(dead + moving) * span / 24.0
    elastic, shift = v["elastic_moment"], v["reduction"]
    if elastic is not None:
        most = 10.0 if v["tall_frame"] == "yes" else 30.0
        if shift > most * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the moment may be cut by at most {most:g} % here (37.1.1).",
                hint="Use a smaller reduction.",
            )
        result["reduced_moment"] = elastic * (1.0 - shift / 100.0)
        result["neutral_axis_limit"] = 0.6 - shift / 100.0
    elif shift > 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: reduction needs elastic_moment.",
            hint="The moments from the coefficients must not be shifted. Give the moment of an elastic analysis.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Moments and shear of continuous beams by coefficients (IS 456)",
        version="1.0.0",
        summary="Bending moments and shear forces of continuous beams and slabs with even loads by the coefficients of IS 456:2000, clause 22.5, and the limits for shifting moments of clause 37.1.1.",
        keywords=(
            "continuous beam",
            "moment coefficients",
            "shear coefficients",
            "redistribution of moments",
            "IS 456",
            "one-way slab",
            "印度规范",
            "连续梁",
            "弯矩系数",
            "剪力系数",
            "弯矩重分布",
        ),
        inputs=(
            positive("fixed_load", "Design dead load and fixed live load on each metre of beam.", "kN/m", "g"),
            not_negative("live_load", "Design live load that is not fixed.", "kN/m", "q"),
            positive("span", "Longest effective span.", "m", "l"),
            positive("shortest_span", "Shortest effective span, if the spans differ.", "m", "l_s", False),
            Param("spans", "Number of spans.", whole=True, unit="1", symbol="n", hard_min=3),
            Param(
                "end_support",
                "How the ends of the beam are held. masonry: built into a wall that holds it only partly.",
                kind="choice",
                choices=("free", "masonry"),
                default="free",
                default_reason="the end can turn",
            ),
            positive(
                "elastic_moment",
                "For shifting moments: the moment of an elastic analysis at the section that you want to relieve, as a size.",
                "kN*m",
                "M_e",
                False,
            ),
            Param(
                "reduction",
                "For shifting moments: how much this moment is cut.",
                unit="percent",
                symbol="δ",
                default=0.0,
                default_reason="no shifting of moments",
                hard_min=0.0,
            ),
            Param(
                "tall_frame",
                "yes: the frame has more than four storeys and gives the building its sideways stability.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the usual case",
            ),
        ),
        outputs=(
            Output("end_span_moment", "Moment near the middle of an end span.", "kN*m", "M_1"),
            Output("first_support_moment", "Moment at the support next to the end. Tension at the top.", "kN*m", "M_B"),
            Output("inner_span_moment", "Moment at the middle of an inner span.", "kN*m", "M_2"),
            Output(
                "inner_support_moment", "Moment at the other inner supports. Only with 4 spans or more.", "kN*m", "M_C"
            ),
            Output("end_support_moment", "Moment at an end that is built into masonry.", "kN*m", "M_A"),
            Output("end_shear", "Shear force at the end support.", "kN", "V_A"),
            Output(
                "first_support_shear_outer",
                "Shear force at the support next to the end, on the side of the end span.",
                "kN",
                "V_B1",
            ),
            Output("first_support_shear_inner", "Shear force at the same support, on the other side.", "kN", "V_B2"),
            Output(
                "inner_support_shear",
                "Shear force at the other inner supports. Only with 4 spans or more.",
                "kN",
                "V_C",
            ),
            Output("reduced_moment", "Elastic moment after the cut.", "kN*m", "M_r"),
            Output(
                "neutral_axis_limit",
                "Largest neutral axis depth over effective depth at a section with this cut.",
                "1",
                "k_x",
            ),
        ),
        formulas=(
            "M_1 = (g/12 + q/10)·l²",
            "M_B = −(g/10 + q/9)·l²",
            "M_2 = (g/16 + q/12)·l²",
            "M_C = −(g/12 + q/9)·l²",
            "V_A = (0.4·g + 0.45·q)·l",
            "V_B1 = 0.6·(g + q)·l",
            "V_B2 = (0.55·g + 0.6·q)·l",
            "V_C = (0.5·g + 0.6·q)·l",
            "Masonry at the end: M_A = −(g + q)·l²/24, V_A = (0.45·g + 0.5·q)·l",
            "M_r = (1 − δ)·M_e, k_x = 0.6 − δ",
            "δ ≤ 30 %, or 10 % for a frame above four storeys that holds the building",
        ),
        assumptions=(
            "The beam has the same section and nearly even loads over all spans.",
            "All moments use the longest span, which is on the safe side.",
        ),
        limitations=(
            SCOPE_IS,
            "The moments from the coefficients must not be shifted (22.7). The part on shifting is for an elastic analysis.",
            "Shifting also needs at least 70 % of the elastic moment as strength at every section, and new moments that balance the loads.",
            "The neutral axis must also stay below the limit of the bars, see mechanical/R-2701.",
            "For unequal spans at a support the code allows the mean of both support moments.",
        ),
        sources=(
            is456("22.5.1", "Moment and shear coefficients, Tables 12 and 13."),
            is456("22.5.2", "Ends that are built into masonry."),
            is456("37.1.1", "Limits for shifting moments."),
        ),
        related=(
            "mechanical/R-2701",
            "mechanical/R-2702",
            "mechanical/R-1403",
            "mechanical/R-1404",
        ),
        formula=_formula,
    )
)
