"""mechanical/Y-4103 — locating error of a hole on a mandrel or pin."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import LOCATING, scope_error

CALC_ID = "mechanical/Y-4103"


def _formula(v, ctx):
    least = v["hole"] - v["pin"]
    if least < 0.0:
        raise scope_error(
            CALC_ID, "the mandrel is larger than the bore.", "A press fit centres the work and has no clearance error."
        )
    spread = v["hole_tolerance"] + v["pin_tolerance"]
    shift = spread / 2.0 if v["contact"] == "one_side" else least + spread
    out = {
        "least_clearance": least,
        "greatest_clearance": least + spread,
        "axis_shift": shift,
        "locating_error": shift + v["outer_tolerance"] / 2.0,
        "runout": least + spread,
    }
    if v["allowed_error"] is not None:
        out["error_use"] = out["locating_error"] / v["allowed_error"]
        if out["error_use"] > 1.0:
            ctx.warn(
                "error_too_large", "The locating error is more than allowed: use a closer fit or an expanding mandrel."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Locating error of a hole on a mandrel or pin",
        version="1.0.0",
        summary="Clearance and locating error of a workpiece that sits with its bore on a mandrel or pin, resting on one side or free to move in any direction, with the runout.",
        keywords=(
            "mandrel",
            "locating pin",
            "clearance error",
            "runout",
            "心轴",
            "定位销",
            "间隙定位误差",
            "径向跳动",
        ),
        inputs=(
            Param(
                "hole", "Smallest diameter of the bore.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("hole_tolerance", "Tolerance of the bore.", unit="mm", symbol="T_D", hard_min=0.0),
            Param(
                "pin",
                "Largest diameter of the mandrel or pin.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("pin_tolerance", "Tolerance of the mandrel or pin.", unit="mm", symbol="T_d", hard_min=0.0),
            Param("contact", "How the work lies on the mandrel.", kind="choice", choices=("one_side", "any_side")),
            Param(
                "outer_tolerance",
                "Tolerance of the outer diameter, if the dimension is measured from the outside of the work.",
                unit="mm",
                symbol="T_o",
                required=False,
                default=0.0,
                default_reason="measured from the axis of the bore",
                hard_min=0.0,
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
            Output("least_clearance", "Smallest clearance.", "mm", "X_1"),
            Output("greatest_clearance", "Largest clearance.", "mm", "X_2"),
            Output("axis_shift", "Spread of the position of the axis.", "mm", "e_1"),
            Output("locating_error", "Error of the dimension from the locating.", "mm", "e"),
            Output("runout", "Largest runout of the outside if the work turns with the mandrel.", "mm", "t_r"),
            Output("error_use", "Locating error over the allowed one.", "1", "u_e"),
        ),
        formulas=(
            "X_1 = D − d, X_2 = X_1 + T_D + T_d",
            "e_1 = (T_D + T_d)/2 (one side), e_1 = X_2 (any side)",
            "e = e_1 + T_o/2, t_r = X_2",
        ),
        assumptions=(
            "Resting on one side, the smallest clearance is the same for every part and can be set off when the tool is set.",
            "The runout is that of a work clamped off centre by half of the largest clearance.",
        ),
        limitations=("Runout of the mandrel itself and out-of-roundness come on top.",),
        sources=(LOCATING,),
        related=(
            "mechanical/Y-4101",
            "mechanical/Y-4102",
            "mechanical/M-1010",
        ),
        formula=_formula,
    )
)
