"""mechanical/M-1016 — position tolerance of a hole pattern for screws and pins."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-1016"
PATTERN = Source(
    title="Hole and screw at their worst sizes and places",
    license_status="own_derivation",
    note="A round position zone with the diameter T lets a hole axis move by T/2 to any side. Through holes in both parts: each hole keeps "
    "free of the screw if H − F ≥ T. Screw fixed in one part: the screw itself moves by T_2/2 and leans out of the other hole, so H − F ≥ T_1 + T_2. "
    "A larger hole gives its extra size to the position if the drawing allows it (maximum material condition).",
)


def _formula(v, ctx):
    screw, hole, tol = v["fastener_diameter"], v["hole_diameter"], v["position_tolerance"]
    fixed = v["joint"] == "fixed"
    if hole is None and tol is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: neither hole_diameter nor position_tolerance is given.",
            hint="Give the smallest hole to get the tolerance, the tolerance to get the hole, or both for a check.",
        )
    other = v["second_tolerance"]
    if other is not None and not fixed:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: second_tolerance is only for a screw that is fixed in one part.",
            hint='Leave second_tolerance out, or set joint to "fixed".',
        )
    out = {}
    if hole is not None:
        gap = hole - screw
        if gap <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the hole ({hole:g} mm) is not larger than the screw ({screw:g} mm).",
                hint="hole_diameter is the smallest size of the clearance hole, fastener_diameter the largest of the screw.",
            )
        limit = gap if not fixed else gap / 2.0 if other is None else gap - other
        if limit <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the position tolerance of the threads uses up the whole clearance.",
                hint=f"second_tolerance has to be below {gap:g} mm for this hole.",
            )
        out["largest_tolerance"] = limit
    used = limit if tol is None else tol
    second = (used if other is None else other) if fixed else 0.0
    out["tolerance_used"] = used
    out["needed_hole"] = screw + used + second
    out["coordinate_tolerance"] = used / (2.0 * math.sqrt(2.0))
    if hole is not None:
        out["worst_clearance"] = hole - out["needed_hole"]
        out["virtual_size"] = hole - used
        if out["worst_clearance"] < -1e-9 * screw:
            ctx.warn("may_not_fit", "At the worst sizes and places the screw does not go through. Use a larger hole.")
    offsets = v["offset_x"], v["offset_y"]
    if offsets != (None, None):
        out["position_error"] = 2.0 * math.hypot(*(x or 0.0 for x in offsets))
        bonus = 0.0
        if v["actual_hole"] is not None:
            if hole is None or v["actual_hole"] < hole:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: actual_hole needs a smallest hole that is not larger.",
                    hint="Give hole_diameter as the smallest allowed size and actual_hole as the measured size.",
                )
            bonus = v["actual_hole"] - hole
        out["bonus_tolerance"] = bonus
        out["allowed_error"] = used + bonus
        out["utilization"] = 100.0 * out["position_error"] / out["allowed_error"]
        if out["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("out_of_position", "The measured hole lies outside its position zone.")
    elif v["actual_hole"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: actual_hole needs the measured offsets.",
            hint="Give offset_x and offset_y as well.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Position tolerance and clearance holes for screws",
        version="1.0.0",
        summary="Position tolerance that a clearance hole allows, or the hole that a tolerance needs, for through holes and for tapped holes, "
        "with the equal plus-minus tolerance and the check of a measured hole.",
        keywords=(
            "position tolerance",
            "true position",
            "floating fastener",
            "fixed fastener",
            "bonus tolerance",
            "maximum material condition",
            "clearance hole size",
            "位置度",
            "位置度公差",
            "补偿公差",
            "最大实体",
            "过孔直径",
            "螺栓孔位置度",
        ),
        inputs=(
            positive("fastener_diameter", "Largest diameter of the screw or pin.", "mm", "F"),
            optional("hole_diameter", "Smallest diameter of the clearance hole.", "mm", "H"),
            optional("position_tolerance", "Diameter of the position zone of the clearance hole.", "mm", "T_1"),
            Param(
                "joint",
                "floating: clearance holes in both parts, with a nut. fixed: the screw or pin sits fast in one part.",
                kind="choice",
                symbol="joint",
                choices=("floating", "fixed"),
            ),
            optional(
                "second_tolerance",
                "Fixed only: position zone of the tapped or pin hole, projected over the clamped part. Left out: as T_1.",
                "mm",
                "T_2",
            ),
            Param("offset_x", "Measured offset of the hole axis in x.", unit="mm", symbol="x", required=False),
            Param("offset_y", "Measured offset of the hole axis in y.", unit="mm", symbol="y", required=False),
            optional(
                "actual_hole",
                "Measured hole diameter. Give it only if the drawing has the maximum material sign.",
                "mm",
                "H_a",
            ),
        ),
        outputs=(
            Output("largest_tolerance", "Largest position tolerance of the clearance hole.", "mm", "T_max"),
            Output("tolerance_used", "Position tolerance used for the other results.", "mm", "T"),
            Output("needed_hole", "Smallest clearance hole for this tolerance.", "mm", "H_req"),
            Output("worst_clearance", "Clearance left at the worst sizes and places.", "mm", "s"),
            Output("coordinate_tolerance", "Plus-minus tolerance of x and y that stays inside the zone.", "mm", "t_xy"),
            Output("virtual_size", "Free hole that is always left: the size of a check pin.", "mm", "H_v"),
            Output("position_error", "Diameter of the zone that the measured hole needs.", "mm", "P"),
            Output("bonus_tolerance", "Extra tolerance from the larger hole.", "mm", "B"),
            Output("allowed_error", "Position tolerance with the extra.", "mm", "T_a"),
            Output("utilization", "Measured error over allowed error.", "percent", "U"),
        ),
        formulas=(
            "floating: T_max = H − F, H_req = F + T",
            "fixed: T_max = (H − F)/2 or H − F − T_2, H_req = F + T + T_2",
            "s = H − H_req, H_v = H − T, t_xy = T/(2·√2)",
            "P = 2·√(x² + y²), B = H_a − H, T_a = T + B, U = P/T_a",
        ),
        assumptions=(
            "Holes are straight and square to the joint face, or the tolerance is given for the projected zone.",
            "All sizes and places are at their worst at the same time.",
        ),
        limitations=(
            "The tolerances of the parts that carry the pattern as a whole are not included.",
            "How a drawing states the position and the maximum material condition is set by ISO 1101 and ISO 2692 or ASME Y14.5, which were not read for this calculation.",
        ),
        sources=(PATTERN,),
        related=("mechanical/M-1010", "mechanical/M-1011"),
        formula=_formula,
    )
)
