"""mechanical/Y-9407 — ra, Rq and Rt of regular surface profiles."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import PROFILES, one_of

CALC_ID = "mechanical/Y-9407"


SHARES = {
    "triangle": (1.0 / 4.0, 1.0 / math.sqrt(12.0)),
    "sine": (1.0 / math.pi, 1.0 / math.sqrt(8.0)),
    "arc": (4.0 / (9.0 * math.sqrt(3.0)), 2.0 / math.sqrt(45.0)),
    "square": (0.5, 0.5),
}


def _formula(v, ctx):
    mean, square = SHARES[v["profile"]]
    given = one_of(CALC_ID, v, ("total_height", "ra", "rq"))
    height = v[given] / {"total_height": 1.0, "ra": mean, "rq": square}[given]
    if v["height_limit"] is not None and height > v["height_limit"] * (1.0 + 1e-9):
        ctx.warn("too_rough", "The height passes the limit.")
    return {
        "height_result": height,
        "ra_result": mean * height,
        "rq_result": square * height,
        "height_over_ra": 1.0 / mean,
        "rq_over_ra": square / mean,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Ra, Rq and Rt of regular surface profiles",
        version="1.0.0",
        summary="Ra and Rq from the total height of a regular profile, or the height from Ra, for triangular marks, sine waves, arcs of a round nose and flat-topped marks.",
        keywords=(
            "surface roughness",
            "Ra",
            "Rq",
            "Rz",
            "Rt",
            "roughness conversion",
            "粗糙度",
            "粗糙度换算",
            "轮廓算术平均偏差",
            "轮廓高度",
        ),
        inputs=(
            Param("profile", "Shape of the marks.", kind="choice", choices=("triangle", "sine", "arc", "square")),
            Param(
                "total_height",
                "Total height of the profile. Give this, ra or rq.",
                unit="um",
                symbol="R_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ra",
                "Arithmetic mean roughness Ra.",
                unit="um",
                symbol="R_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rq",
                "Root mean square roughness Rq.",
                unit="um",
                symbol="R_q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height_limit",
                "Largest height allowed.",
                unit="um",
                symbol="R_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("height_result", "Total height.", "um", "R_t1"),
            Output("ra_result", "Ra.", "um", "R_a1"),
            Output("rq_result", "Rq.", "um", "R_q1"),
            Output("height_over_ra", "Height over Ra.", "1", "k_a"),
            Output("rq_over_ra", "Rq over Ra.", "1", "k_q"),
        ),
        formulas=(
            "triangle: R_a = R_t/4, R_q = R_t/√12",
            "sine: R_a = R_t/π, R_q = R_t/√8",
            "arc: R_a = 4·R_t/(9·√3), R_q = 2·R_t/√45",
            "square: R_a = R_q = R_t/2",
        ),
        assumptions=(
            "The marks repeat evenly, and nothing else roughens the surface.",
            "Arcs are shallow, so that each one is a parabola.",
        ),
        limitations=(
            "Ground, lapped and blasted surfaces are irregular: their height is often 5 to 10 times Ra, so measure both values.",
            "Rz of a standard is a mean over sampling lengths; it equals the total height only for an even profile.",
        ),
        sources=(PROFILES,),
        related=(
            "mechanical/Y-1302",
            "mechanical/Y-9403",
            "mechanical/Y-9401",
        ),
        formula=_formula,
    )
)
