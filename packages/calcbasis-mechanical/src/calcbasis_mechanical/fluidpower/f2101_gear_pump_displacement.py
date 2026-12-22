"""mechanical/F-2101 — displacement of an external gear pump from its gears."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, register

from ._common import efficiency
from ._geometry import ESPOSITO_PUMPS, NPTEL_DISPLACEMENT, SPEED_OPTIONAL, delivered
from ._oil import positive

CALC_ID = "mechanical/F-2101"


def _formula(v, ctx):
    da, di = v["outside_diameter"], v["inside_diameter"]
    return delivered(math.pi / 4.0 * (da**2 - di**2) * v["gear_width"] / 1000.0, v)


register(
    Calculation(
        id=CALC_ID,
        name="External gear pump displacement",
        version="1.0.0",
        summary=(
            "Geometric displacement of an external gear pump or gear motor with two equal gears, from the outside "
            "and inside diameter of the teeth and the gear width, V_g = π/4·(D_o² − D_i²)·b, and the flow at a speed."
        ),
        keywords=(
            "gear pump displacement",
            "external gear pump",
            "gear motor",
            "tooth width",
            "geometric displacement",
            "齿轮泵排量",
            "外啮合齿轮泵",
            "齿宽",
            "齿顶圆",
        ),
        inputs=(
            positive("outside_diameter", "Outside diameter of the gears.", "mm", "D_o"),
            positive(
                "inside_diameter",
                "Inside diameter: the circle that the tips of the other gear reach, twice the centre distance less "
                "the outside diameter.",
                "mm",
                "D_i",
            ),
            positive("gear_width", "Width of the gears.", "mm", "b"),
            SPEED_OPTIONAL,
            efficiency(
                "volumetric_efficiency",
                "Volumetric efficiency of the pump.",
                "η_v",
                required=False,
                default=1.0,
                default_reason="theoretical flow without leakage",
            ),
        ),
        checks=(
            Check(
                "outside_larger",
                "hard",
                "The outside diameter must be larger than the inside diameter.",
                lambda v: v["outside_diameter"] > v["inside_diameter"],
                hint="Check that the two diameters were not swapped.",
            ),
        ),
        outputs=(
            Output("displacement", "Geometric displacement per revolution.", "cm**3/rev", "V_g"),
            Output("flow", "Flow at the speed, with the volumetric efficiency.", "L/min", "Q"),
        ),
        formulas=("V_g = π/4·(D_o² − D_i²)·b", "Q = V_g·n·η_v"),
        assumptions=(
            "Two equal gears. The tooth of one gear takes as much room as the gap it fills, so both gears together "
            "move the ring between the two circles once per revolution.",
        ),
        limitations=(
            "The displacement in the catalogue differs by a few percent, as the gap is a little larger than the tooth.",
            "Not for internal gear or gerotor machines.",
        ),
        sources=(ESPOSITO_PUMPS, NPTEL_DISPLACEMENT),
        related=("mechanical/F-2001", "mechanical/F-2104", "mechanical/F-2005"),
        formula=_formula,
    )
)
