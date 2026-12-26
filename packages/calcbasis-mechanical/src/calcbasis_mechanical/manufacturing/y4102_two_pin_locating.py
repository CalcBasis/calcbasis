"""mechanical/Y-4102 — locating by a plane and two pins: errors and diamond pin."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import LOCATING, scope_error

CALC_ID = "mechanical/Y-4102"


def _formula(v, ctx):
    for i in ("1", "2"):
        if v[f"pin_{i}"] > v[f"hole_{i}"]:
            raise scope_error(
                CALC_ID, f"pin {i} is larger than its hole.", "Give the smallest hole and the largest pin."
            )
        if v[f"pin_{i}_tolerance"] >= v[f"pin_{i}"]:
            raise scope_error(CALC_ID, f"the tolerance of pin {i} is not less than its diameter.", "Check the units.")
    if v["distance"] <= (v["hole_1"] + v["hole_2"]) / 2.0:
        raise scope_error(CALC_ID, "the two holes overlap.", "Check the distance of the holes.")
    shift = [v[f"hole_{i}"] - v[f"pin_{i}"] + v[f"hole_{i}_tolerance"] + v[f"pin_{i}_tolerance"] for i in ("1", "2")]
    offset = v["hole_spacing_tolerance"] + v["pin_spacing_tolerance"] - (v["hole_1"] - v["pin_1"]) / 2.0
    out = {
        "shift": shift[0],
        "side_shift_2": shift[1],
        "rotation": math.degrees(math.atan(sum(shift) / (2.0 * v["distance"]))) * 60.0,
        "offset_needed": max(offset, 0.0),
    }
    room = (v["hole_2"] ** 2 - v["pin_2"] ** 2) / 4.0
    if offset <= (v["hole_2"] - v["pin_2"]) / 2.0:
        ctx.warn("round_pin_fits", "The clearances take up the spacing tolerances: the second pin can stay round.")
        return out
    land = room / offset - offset
    if land <= 0.0:
        raise scope_error(
            CALC_ID,
            "even a sharp edge on the second pin does not let every part fit.",
            "Give this pin more clearance or narrow the spacing tolerances.",
        )
    out |= {"land_width": land, "land_share": land / v["pin_2"]}
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Locating by a plane and two pins: errors and diamond pin",
        version="1.0.0",
        summary="Shift and rotation of a workpiece on a round and a relieved pin, and the widest cylindrical land that the relieved pin may have so that every part still fits.",
        keywords=(
            "diamond pin",
            "relieved pin",
            "two pin location",
            "dowel locating",
            "一面两销",
            "削边销",
            "菱形销",
            "定位误差",
        ),
        inputs=(
            Param(
                "hole_1",
                "Smallest diameter of the hole on the round pin.",
                unit="mm",
                symbol="D_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("hole_1_tolerance", "Tolerance of this hole.", unit="mm", symbol="T_D1", hard_min=0.0),
            Param(
                "pin_1",
                "Largest diameter of the round pin.",
                unit="mm",
                symbol="d_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("pin_1_tolerance", "Tolerance of this pin.", unit="mm", symbol="T_d1", hard_min=0.0),
            Param(
                "hole_2",
                "Smallest diameter of the hole on the relieved pin.",
                unit="mm",
                symbol="D_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("hole_2_tolerance", "Tolerance of this hole.", unit="mm", symbol="T_D2", hard_min=0.0),
            Param(
                "pin_2",
                "Largest diameter over the lands of the relieved pin.",
                unit="mm",
                symbol="d_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("pin_2_tolerance", "Tolerance of this diameter.", unit="mm", symbol="T_d2", hard_min=0.0),
            Param("distance", "Distance of the holes.", unit="mm", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "hole_spacing_tolerance",
                "Tolerance of the distance of the holes, as ± value.",
                unit="mm",
                symbol="δ_h",
                hard_min=0.0,
            ),
            Param(
                "pin_spacing_tolerance",
                "Tolerance of the distance of the pins, as ± value.",
                unit="mm",
                symbol="δ_p",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("shift", "Largest movement at the round pin, in any direction.", "mm", "e_1"),
            Output("side_shift_2", "Largest movement at the relieved pin, across the line of the pins.", "mm", "e_2"),
            Output("rotation", "Largest rotation to either side.", "arcmin", "φ"),
            Output("offset_needed", "Offset along the line of the pins that the relieved pin must take up.", "mm", "a"),
            Output("land_width", "Widest cylindrical land of the relieved pin.", "mm", "b"),
            Output("land_share", "Land over the pin diameter.", "1", "r_b"),
        ),
        formulas=(
            "e_1 = D_1 + T_D1 − (d_1 − T_d1), e_2 = D_2 + T_D2 − (d_2 − T_d2)",
            "φ = arctan((e_1 + e_2)/(2·L))",
            "a = δ_h + δ_p − (D_1 − d_1)/2",
            "b = (D_2² − d_2²)/(4·a) − a",
        ),
        assumptions=(
            "The relieved pin stands with its lands across the line of the two pins.",
            "The largest pins meet the smallest holes at the limit of both distances.",
            "The clearance at the round pin helps to take up the spacing error.",
        ),
        limitations=(
            "A narrow land wears quickly.",
            "Squareness of holes and pins is not included.",
        ),
        sources=(LOCATING,),
        related=(
            "mechanical/Y-4101",
            "mechanical/Y-4103",
            "mechanical/Y-4106",
            "mechanical/M-1010",
        ),
        formula=_formula,
    )
)
