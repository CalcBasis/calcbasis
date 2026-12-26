"""mechanical/Z-5310 — width between the guard rails of a conveyor bend."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import ROLLER_CODE, one_of, scope_error

CALC_ID = "mechanical/Z-5310"


def _formula(v, ctx):
    radius, width, gap = v["inner_radius"], v["load_width"], v["clearance"]
    near = radius + width
    if one_of(CALC_ID, v, ("load_length", "rail_distance")) == "load_length":
        length = v["load_length"]
    else:
        room = v["rail_distance"] - gap - width
        if room <= 0.0:
            raise scope_error(CALC_ID, "the load is too wide for these rails.", "Increase the distance of the rails.")
        length = 2.0 * math.sqrt(room * (room + 2.0 * near))
    extra = (length / 2.0) ** 2 / (math.hypot(near, length / 2.0) + near)
    return {
        "needed_distance": width + extra + gap,
        "outer_radius": radius + width + extra + gap,
        "longest_load": length,
        "swept_width": width + extra,
        "extra_width": extra,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Width between the guard rails of a conveyor bend",
        version="1.0.0",
        summary="Distance between inner and outer guard rail that a rectangular load needs to pass a bend, or the longest load for a given distance.",
        keywords=(
            "conveyor curve width",
            "guard rail clearance",
            "box in a bend",
            "conveyor bend",
            "弯道宽度",
            "护栏间隙",
            "件货转弯",
            "净宽",
            "转弯卡住",
        ),
        inputs=(
            Param(
                "load_width",
                "Width of the load across the conveyor.",
                unit="mm",
                symbol="w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inner_radius",
                "Radius of the inner guard rail.",
                unit="mm",
                symbol="r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_length",
                "Length of the load. Give this or the width between the rails.",
                unit="mm",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rail_distance",
                "Distance between the guard rails.",
                unit="mm",
                symbol="K_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "clearance",
                "Clearance at the outer corners.",
                unit="mm",
                symbol="c",
                required=False,
                default=50.0,
                default_reason="least value of IS 5895",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("needed_distance", "Distance between inner and outer guard rail.", "mm", "K"),
            Output("outer_radius", "Radius of the outer guard rail.", "mm", "r_o"),
            Output("longest_load", "Longest load that passes.", "mm", "l_max"),
            Output("swept_width", "Width that the load sweeps, without clearance.", "mm", "s"),
            Output(
                "extra_width", "Distance needed above that on a straight section with the same clearance.", "mm", "s_x"
            ),
        ),
        formulas=(
            "K = √((r + w)² + (l/2)²) + c − r",
            "l_max = 2·√((r + K_a − c)² − (r + w)²)",
            "s = K − c, s_x = K − c − w, r_o = r + K",
        ),
        assumptions=("The load is a rectangle whose inner side touches the inner rail in the middle of its length.",),
        limitations=(
            "A load that turns crosswise, or that enters the bend askew, needs more.",
            "The code measures the radius to the inner face of the inner rail.",
        ),
        sources=(ROLLER_CODE,),
        related=(
            "mechanical/Z-5309",
            "mechanical/Z-5301",
        ),
        formula=_formula,
    )
)
