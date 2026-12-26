"""mechanical/J-6603 — bearing of timber across the grain (IS 883)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import IS_SCOPE, is883, missing, on_line

CALC_ID = "mechanical/J-6603"


_LENGTHS = (15.0, 25.0, 40.0, 50.0, 75.0, 100.0, 150.0)
_FACTORS = (1.67, 1.40, 1.25, 1.20, 1.13, 1.10, 1.00)  # Table 13


def _formula(v, ctx):
    strength = v["bearing_strength"]
    if v["angle"] < 90.0:
        along = v["compressive_strength"]
        if along is None:
            raise missing(
                CALC_ID, "a force at an angle needs compressive_strength.", "Give the stress along the grain."
            )
        sine = math.sin(math.radians(v["angle"])) ** 2
        strength = along * strength / (along * sine + strength * (1.0 - sine))
    factor = 1.0
    if v["position"] == "inner":
        factor = on_line(min(max(v["length"], 15.0), 150.0), _LENGTHS, _FACTORS)
    area = v["width"] * v["length"] if v["area"] is None else v["area"]
    stress, allowed = 1000.0 * v["force"] / area, factor * strength
    if stress > allowed * (1.0 + 1e-9):
        ctx.warn("overloaded", "The timber is crushed at the bearing.")
    return {
        "utilization": stress / allowed,
        "stress": stress,
        "permissible_stress": allowed,
        "length_factor": factor,
        "capacity": allowed * area / 1000.0,
        "needed_length": 1000.0 * v["force"] / (v["width"] * strength),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bearing of timber across the grain (IS 883)",
        version="1.0.0",
        summary="Bearing stress at a support, under a load or under a washer, with the factor for short bearings and the angle to the grain, and the length that is needed.",
        keywords=(
            "bearing",
            "support",
            "washer",
            "compression perpendicular to grain",
            "横纹承压",
            "支承长度",
            "垫板",
            "承压",
            "IS 883",
            "timber",
            "India",
            "permissible stress",
            "木结构",
            "印度规范",
        ),
        inputs=(
            Param(
                "force",
                "Force on the bearing under working loads.",
                unit="kN",
                symbol="N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width of the bearing, across the grain.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Length of the bearing along the grain, or diameter of a washer.",
                unit="mm",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing_strength",
                "Permissible compression across the grain, from mechanical/J-5201.",
                unit="MPa",
                symbol="f_cn",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "position",
                "end: less than 75 mm from the end of the member. inner: 75 mm or more from it.",
                kind="choice",
                choices=("end", "inner"),
                required=False,
                default="end",
                default_reason="the safe case",
            ),
            Param(
                "angle",
                "Angle between the force and the grain.",
                unit="deg",
                symbol="θ",
                required=False,
                default=90.0,
                default_reason="across the grain",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "compressive_strength",
                "Permissible compression along the grain, for a force at an angle.",
                unit="MPa",
                symbol="f_cp",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "area",
                "Net bearing area, if it is not width times length, for example of a round washer.",
                unit="mm**2",
                symbol="A_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("stress", "Bearing stress.", "MPa", "f_ac"),
            Output("permissible_stress", "Permissible stress with all factors.", "MPa", "f_cθ"),
            Output("length_factor", "Factor for the length of the bearing.", "1", "K_7"),
            Output("capacity", "Permissible force.", "kN", "N_p"),
            Output("needed_length", "Length that is needed at this width, without the length factor.", "mm", "l_n"),
        ),
        formulas=(
            "N/(b·l) ≤ K_7·f_cθ",
            "K_7 = 1.67, 1.40, 1.25, 1.20, 1.13, 1.10, 1.00 at l = 15, 25, 40, 50, 75, 100, 150 mm",
            "at the end of a member K_7 = 1",
            "f_cθ = f_cp·f_cn/(f_cp·sin² θ + f_cn·cos² θ)",
        ),
        assumptions=(
            "The stress is even over the bearing; the slope of a bent beam does not count.",
            "Between the lengths of Table 13 the factor runs on a straight line, and below 15 mm it stays at 1.67.",
        ),
        limitations=(
            IS_SCOPE,
            "Beams on masonry or concrete need a bearing of at least 75 mm, whatever the stress.",
        ),
        sources=(
            is883(
                "7.5.8.1, 7.5.8.3.1, Table 13",
                "Bearing stress, its factor and the angle to the grain. The equations were read from a scan of the 1994 edition; the text of 2016 has the same clauses.",
            ),
        ),
        related=(
            "mechanical/J-5201",
            "mechanical/J-6601",
            "mechanical/J-5303",
        ),
        formula=_formula,
    )
)
