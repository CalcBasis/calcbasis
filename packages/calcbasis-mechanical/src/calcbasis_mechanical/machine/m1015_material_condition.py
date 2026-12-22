"""mechanical/M-1015 — maximum material requirement: bonus tolerance and virtual size."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-1015"
SIZES = Source(
    title="Bonus tolerance from the limits of size",
    license_status="own_derivation",
    note="A hole of the size d_a whose axis is off within a zone of the diameter t leaves room for a pin of d_a − t. If the pin that always has to go in "
    "is d_V = d_M − T, the hole may use t = T + (d_a − d_M). A shaft and the least material requirement follow in the same way. "
    "ISO 2692 and ASME Y14.5 define the requirements; their texts were not read.",
)


def _formula(v, ctx):
    low, high, given = v["lower_size"], v["upper_size"], v["tolerance"]
    if high <= low:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the upper size {high:g} mm is not above the lower size {low:g} mm.",
            hint="Give both limits of size, such as 10.0 and 10.2 mm.",
        )
    hole = v["feature"] == "hole"
    most, least = (low, high) if hole else (high, low)
    grow = -1.0 if hole else 1.0  # side to which a deviation makes the feature fill more room
    span = high - low
    kind = v["requirement"]
    if kind == "maximum_material":
        start, largest = most, given + span
        full, empty = most + grow * given, least - grow * largest
    elif kind == "least_material":
        start, largest = least, given + span
        full, empty = most + grow * largest, least - grow * given
    else:
        start, largest = None, given
        full, empty = most + grow * given, least - grow * given
    if min(full, empty) <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the tolerance is larger than the feature.",
            hint="Check the unit of tolerance and the limits of size.",
        )
    out = {
        "maximum_material_size": most,
        "least_material_size": least,
        "filled_size": full,
        "opposite_size": empty,
        "largest_tolerance": largest,
    }
    size = v["actual_size"]
    if size is not None:
        if not low <= size <= high:
            ctx.warn(
                "size_out_of_limits", "The measured size is outside its limits. The part is bad, whatever its position."
            )
        bonus = 0.0
        if start is not None:
            bonus = min(max(size - start if start == low else start - size, 0.0), span)
        out["bonus"] = bonus
        out["allowed_deviation"] = given + bonus
    if v["measured_deviation"] is not None:
        if size is None and start is not None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the measured size is needed to judge a deviation.",
                hint="Give actual_size, because the allowed deviation depends on it.",
            )
        allowed = out.get("allowed_deviation", given)
        out["margin"] = allowed - v["measured_deviation"]
        if out["margin"] < -1e-12:
            ctx.warn("deviation_too_large", "The measured deviation is larger than the tolerance with its bonus.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Maximum material requirement: bonus tolerance and virtual size",
        version="1.0.0",
        summary="Position or orientation tolerance that a hole or a pin may use at its measured size under the maximum or least material "
        "requirement, with the virtual size for the gauge and the largest possible tolerance.",
        keywords=(
            "maximum material condition",
            "MMC",
            "MMR",
            "bonus tolerance",
            "virtual condition",
            "least material condition",
            "functional gauge size",
            "最大实体要求",
            "最小实体要求",
            "补偿公差",
            "实效尺寸",
            "功能量规",
            "位置度补偿",
        ),
        inputs=(
            Param(
                "feature",
                "Hole (inside) or shaft (pin, outside).",
                kind="choice",
                symbol="feature",
                choices=("hole", "shaft"),
            ),
            positive("lower_size", "Lower limit of size.", "mm", "d_l"),
            positive("upper_size", "Upper limit of size.", "mm", "d_u"),
            Param(
                "tolerance",
                "Tolerance in the drawing: diameter of the zone. Zero is allowed.",
                unit="mm",
                symbol="T",
                hard_min=0.0,
            ),
            Param(
                "requirement",
                "maximum_material (M in a circle), least_material (L in a circle) or none.",
                kind="choice",
                symbol="req",
                choices=("maximum_material", "least_material", "none"),
                default="maximum_material",
                default_reason="usual for clearance holes",
            ),
            optional("actual_size", "Measured size of the hole or shaft.", "mm", "d_a"),
            Param(
                "measured_deviation",
                "Measured deviation as the diameter of the smallest zone: twice the offset of the axis.",
                unit="mm",
                symbol="t_a",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("allowed_deviation", "Tolerance at the measured size.", "mm", "t_z"),
            Output("bonus", "Extra tolerance from the measured size.", "mm", "B"),
            Output("margin", "Allowed less measured deviation; below zero the part is bad.", "mm", "Δ t"),
            Output("largest_tolerance", "Tolerance at the size with the largest bonus.", "mm", "T_max"),
            Output(
                "filled_size",
                "Room that a shaft can fill, or the pin that always fits a hole. Virtual size and gauge size with maximum material.",
                "mm",
                "d_V",
            ),
            Output(
                "opposite_size",
                "Limit to the other side: largest room a hole can reach, or smallest core of a shaft. Virtual size with least material.",
                "mm",
                "d_R",
            ),
            Output("maximum_material_size", "Smallest hole or largest shaft.", "mm", "d_M"),
            Output("least_material_size", "Largest hole or smallest shaft.", "mm", "d_L"),
        ),
        formulas=(
            "hole: d_M = d_l, d_L = d_u; shaft: d_M = d_u, d_L = d_l",
            "maximum material: B = |d_a − d_M|; least material: B = |d_a − d_L|; none: B = 0",
            "t_z = T + B, T_max = T + d_u − d_l, Δt = t_z − t_a",
            "maximum material, hole: d_V = d_M − T, d_R = d_L + T_max",
            "maximum material, shaft: d_V = d_M + T, d_R = d_L − T_max",
            "least material, hole: d_V = d_M − T_max, d_R = d_L + T",
            "least material, shaft: d_V = d_M + T_max, d_R = d_L − T",
        ),
        assumptions=("The feature is a true cylinder of the measured size; its own errors of form count as size.",),
        limitations=(
            "Bonus from a datum with its own maximum material requirement is not included.",
            "With several holes on one gauge all of them have to fit at the same time.",
        ),
        sources=(SIZES,),
        related=("mechanical/M-1016", "mechanical/M-1003", "mechanical/M-1010"),
        formula=_formula,
    )
)
