"""mechanical/R-3107 — Load of a two-way slab on its beams."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    statics,
)

CALC_ID = "mechanical/R-3107"


def _formula(v, ctx):
    short, long, load = v["short_side"], v["long_side"], v["load"]
    if long < short:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: long_side must not be below short_side.", hint="Swap the two sides."
        )
    peak = load * short / 2.0 * v["slabs"]
    part = short / (2.0 * long)
    if long / short > 3.0:
        ctx.warn(
            "one_way",
            "The long side is more than three times the short one. Such a slab hands nearly all of its load to the long beams.",
        )
    return {
        "peak_load": peak,
        "end_part": part,
        "short_beam_total": peak * short / 2.0,
        "long_beam_total": peak * long * (1.0 - part),
        "short_even_ends": 0.625 * peak,
        "long_even_ends": (1.0 - 2.0 * part**2 + part**3) * peak,
        "short_even_middle": 2.0 / 3.0 * peak,
        "long_even_middle": (1.0 - 4.0 / 3.0 * part**2) * peak,
        "short_moment": peak * short**2 / 12.0,
        "long_moment": peak * long**2 / 8.0 * (1.0 - 4.0 / 3.0 * part**2),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Load of a two-way slab on its beams",
        version="1.0.0",
        summary="Triangle and trapezoid load that a two-way slab hands over to the beams on its short and long sides, with the even loads that give the same moment at held ends or at midspan.",
        keywords=(
            "two-way slab load",
            "supporting beam",
            "triangular load",
            "trapezoidal load",
            "equivalent uniform load",
            "tributary area",
            "双向板",
            "支承梁荷载",
            "三角形荷载",
            "梯形荷载",
            "等效均布荷载",
            "导荷",
        ),
        inputs=(
            positive("short_side", "Short side of the slab, between the centres of the beams.", "m", "l_1"),
            positive("long_side", "Long side of the slab.", "m", "l_2"),
            positive("load", "Even load on the slab.", "kPa", "q"),
            Param(
                "slabs",
                "Number of equal slabs that rest on the beam: 1 for an edge beam, 2 for an inner beam.",
                unit="1",
                symbol="n",
                default=1.0,
                default_reason="an edge beam",
                hard_min=1.0,
                hard_max=2.0,
            ),
        ),
        outputs=(
            Output("peak_load", "Largest load on the beams.", "kN/m", "p"),
            Output("short_beam_total", "Whole load on the beam at the short side.", "kN", "F_1"),
            Output("long_beam_total", "Whole load on the beam at the long side.", "kN", "F_2"),
            Output("short_even_ends", "Short beam: even load with the same moments at held ends.", "kN/m", "p_1e"),
            Output("long_even_ends", "Long beam: even load with the same moments at held ends.", "kN/m", "p_2e"),
            Output(
                "short_even_middle",
                "Short beam: even load with the same moment at midspan on two supports.",
                "kN/m",
                "p_1m",
            ),
            Output("long_even_middle", "Long beam: the same.", "kN/m", "p_2m"),
            Output("short_moment", "Short beam: moment at midspan on two supports.", "kN*m", "M_1"),
            Output("long_moment", "Long beam: the same.", "kN*m", "M_2"),
            Output("end_part", "Length of the sloping part of the trapezoid over the length of the beam.", "1", "a"),
        ),
        formulas=(
            "p = n·q·l_1/2, a = l_1/(2·l_2)",
            "F_1 = p·l_1/2, F_2 = p·l_2·(1 − a)",
            "p_1e = 5/8·p, p_2e = (1 − 2·a² + a³)·p",
            "p_1m = 2/3·p, p_2m = (1 − 4/3·a²)·p",
            "M_1 = p·l_1²/12, M_2 = p·l_2²/8·(1 − 4/3·a²)",
        ),
        assumptions=(
            "The slab is split by lines at 45° from its corners, and each part goes to the beam at its side.",
            "All four sides rest on beams of about the same stiffness and hold the slab alike.",
        ),
        limitations=(
            "If one edge is free or much softer than the others, the lines move.",
            "Add the own weight of the beam and of walls on it.",
            "The even loads give the right moments, but not the right shear force: take the whole loads for the shear.",
        ),
        sources=(statics,),
        related=(
            "mechanical/R-3102",
            "mechanical/R-2002",
        ),
        formula=_formula,
    )
)
