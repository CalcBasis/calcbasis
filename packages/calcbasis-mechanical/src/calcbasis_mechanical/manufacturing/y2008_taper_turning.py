"""mechanical/Y-2008 — taper turning: compound slide angle and tailstock offset."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SHAPE, need, scope_error

CALC_ID = "mechanical/Y-2008"


def _formula(v, ctx):
    big, small, length, work = v["large_diameter"], v["small_diameter"], v["taper_length"], v["work_length"]
    if small >= big:
        raise scope_error(CALC_ID, "the small diameter must be less than the large one.", "Swap the diameters.")
    rise = (big - small) / 2.0
    angle = math.atan2(rise, length)
    out = {
        "taper_ratio": 2.0 * rise / length,
        "half_angle": math.degrees(angle),
        "compound_travel": math.hypot(length, rise),
    }
    if work is not None:
        if work < length * (1.0 - 1e-12):
            raise scope_error(CALC_ID, "the work is shorter than its taper.", "Give the length between the centres.")
        out["tailstock_offset"] = work * math.sin(angle)
        out["short_formula_offset"] = work * rise / length
        limit = v["greatest_offset"]
        if limit is not None and out["tailstock_offset"] > limit:
            ctx.warn("offset_too_large", "The tailstock cannot be moved that far: use the compound slide instead.")
    elif v["greatest_offset"] is not None:
        need(CALC_ID, v, ("work_length",), "the tailstock offset")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Taper turning: compound slide angle and tailstock offset",
        version="1.0.0",
        summary="Angle to set on the compound slide and offset of the tailstock for turning a taper between centres, with the error that the usual short formula makes.",
        keywords=(
            "taper turning",
            "tailstock offset",
            "compound rest angle",
            "taper per foot",
            "车锥度",
            "尾座偏移",
            "小刀架转角",
            "锥度加工",
        ),
        inputs=(
            Param(
                "large_diameter",
                "Large diameter of the taper.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("small_diameter", "Small diameter of the taper; 0 for a point.", unit="mm", symbol="d", hard_min=0.0),
            Param(
                "taper_length",
                "Length of the taper along the axis.",
                unit="mm",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "work_length",
                "Length of the work between the centres, for the tailstock offset.",
                unit="mm",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "greatest_offset",
                "Largest offset that the tailstock allows.",
                unit="mm",
                symbol="S_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("taper_ratio", "Taper: change of diameter over length.", "1", "C"),
            Output("half_angle", "Angle between the surface and the axis; set this on the compound slide.", "deg", "α"),
            Output("tailstock_offset", "Sideways offset of the tailstock.", "mm", "S"),
            Output("short_formula_offset", "Offset from the usual short formula, always a little larger.", "mm", "S_0"),
            Output("compound_travel", "Travel of the compound slide along the surface.", "mm", "s"),
        ),
        formulas=(
            "C = (D − d)/l",
            "α = arctan((D − d)/(2·l))",
            "S = L·sin α",
            "S_0 = L·(D − d)/(2·l)",
            "s = l/cos α",
        ),
        assumptions=(
            "The tool stands exactly at centre height.",
            "The work length is the distance between the points of the two centres in the centre holes.",
        ),
        limitations=(
            "With the tailstock set over, the centres sit askew in their holes; ball centres avoid uneven wear.",
            "A tool above or below centre height turns a slightly curved cone.",
        ),
        sources=(SHAPE,),
        related=(
            "mechanical/M-1018",
            "mechanical/M-1021",
            "mechanical/Y-2002",
        ),
        formula=_formula,
    )
)
