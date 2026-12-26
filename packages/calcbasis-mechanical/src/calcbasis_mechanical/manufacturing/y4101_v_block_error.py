"""mechanical/Y-4101 — locating error of a shaft in a V-block."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import LOCATING, scope_error

CALC_ID = "mechanical/Y-4101"


def _formula(v, ctx):
    tolerance = v["diameter_tolerance"]
    if tolerance >= v["diameter"]:
        raise scope_error(CALC_ID, "the tolerance is not less than the diameter.", "Check the units.")
    lever = 1.0 / math.sin(math.radians(v["included_angle"]) / 2.0)
    out = {
        "axis_shift": tolerance / 2.0 * lever,
        "top_shift": tolerance / 2.0 * (lever + 1.0),
        "bottom_shift": tolerance / 2.0 * (lever - 1.0),
        "axis_height": v["diameter"] / 2.0 * lever,
    }
    out["locating_error"] = out[v["dimension_from"] + "_shift"]
    if v["allowed_error"] is not None:
        out["error_use"] = out["locating_error"] / v["allowed_error"]
        if out["error_use"] > 1.0:
            ctx.warn(
                "error_too_large", "The locating error is more than allowed: measure from another line or change it."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Locating error of a shaft in a V-block",
        version="1.0.0",
        summary="Movement of the axis, the top line and the bottom line of a shaft in a V-block that follows from the tolerance of its diameter.",
        keywords=(
            "V-block",
            "locating error",
            "datum shift",
            "fixture",
            "V形块",
            "定位误差",
            "基准位移",
            "夹具",
        ),
        inputs=(
            Param(
                "diameter",
                "Largest diameter of the shaft.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "diameter_tolerance",
                "Tolerance of the diameter (largest less smallest).",
                unit="mm",
                symbol="T_d",
                hard_min=0.0,
            ),
            Param(
                "included_angle",
                "Angle between the faces of the V-block.",
                unit="deg",
                symbol="α",
                required=False,
                default=90.0,
                default_reason="common V-block",
                hard_max=170.0,
                hard_min=10.0,
            ),
            Param(
                "dimension_from",
                "From where the dimension to be machined is measured, in the direction of the bisector.",
                kind="choice",
                choices=("axis", "top", "bottom"),
            ),
            Param(
                "allowed_error",
                "Locating error that the tolerance of the work leaves room for.",
                unit="mm",
                symbol="e_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("locating_error", "Error of the dimension from the locating.", "mm", "e"),
            Output("axis_shift", "Movement of the axis.", "mm", "e_1"),
            Output("top_shift", "Movement of the top line.", "mm", "e_2"),
            Output("bottom_shift", "Movement of the bottom line.", "mm", "e_3"),
            Output("axis_height", "Height of the axis over the point of the V for the largest shaft.", "mm", "H"),
            Output("error_use", "Locating error over the allowed one.", "1", "u_e"),
        ),
        formulas=(
            "H = d/(2·sin(α/2))",
            "e_1 = T_d/(2·sin(α/2))",
            "e_2 = T_d/2·(1/sin(α/2) + 1)",
            "e_3 = T_d/2·(1/sin(α/2) − 1)",
        ),
        assumptions=(
            "The shaft is round and touches both faces.",
            "The dimension runs along the bisector of the V; across it the V-block centres the shaft without error.",
        ),
        limitations=(
            "Errors of the V-block, of the setting and of the machine come on top.",
            "Out-of-round shafts, above all three-lobed ones, move differently.",
        ),
        sources=(LOCATING,),
        related=(
            "mechanical/Y-4102",
            "mechanical/Y-4103",
            "mechanical/Y-4106",
            "mechanical/M-1010",
        ),
        formula=_formula,
    )
)
