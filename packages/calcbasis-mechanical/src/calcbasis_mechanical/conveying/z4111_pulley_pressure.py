"""mechanical/Z-4111 — belt pressure and lagging shear on a drive pulley."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import WRAP_PRESSURE, scope_error

CALC_ID = "mechanical/Z-4111"


def _formula(v, ctx):
    tight, slack = v["tight_tension"], v["slack_tension"]
    if slack > tight:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the slack side is tighter than the tight side.", hint="Swap them."
        )
    if (v["lagging_thickness"] is None) != (v["lagging_shear_modulus"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: the lagging needs thickness and shear modulus.", hint="Give both or none."
        )
    face = v["pulley_diameter"] * v["belt_width"] / 2000.0  # pressure in MPa = kN over this
    wrap = math.radians(v["wrap"])
    creep = math.log(tight / slack) / v["friction"]
    if creep > wrap * (1.0 + 1e-12):
        raise scope_error(
            CALC_ID, "the belt slips: the wrap is too small for these tensions.", "Raise the slack tension."
        )
    out = {
        "tight_pressure": tight / face,
        "slack_pressure": slack / face,
        "mean_pressure": (tight + slack) / 2.0 / face,
        "mean_shear": (tight - slack) / face / wrap,
        "creep_arc": math.degrees(creep),
        "rest_arc": v["wrap"] - math.degrees(creep),
        "effective_pull": tight - slack,
    }
    if tight > slack:
        out["greatest_shear"] = v["friction"] * tight / face
        if v["lagging_thickness"] is not None:
            out["lagging_shift"] = out["greatest_shear"] * v["lagging_thickness"] / v["lagging_shear_modulus"]
    if v["pressure_limit"] is not None and out["tight_pressure"] > v["pressure_limit"] * (1.0 + 1e-12):
        ctx.warn("pressure_too_high", "The belt presses harder than allowed: take a larger pulley.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Belt pressure and lagging shear on a drive pulley",
        version="1.0.0",
        summary="Pressure of the belt on a pulley where it arrives and leaves, the arc on which it creeps, and the mean and greatest shear stress that a drive pulley and its lagging pass to the belt.",
        keywords=(
            "pulley surface pressure",
            "lagging shear stress",
            "creep arc",
            "drive pulley lagging",
            "ceramic lagging",
            "滚筒面压",
            "包胶",
            "胶面剪应力",
            "滑动弧",
            "驱动滚筒",
        ),
        inputs=(
            Param(
                "tight_tension",
                "Tension on the tight side.",
                unit="kN",
                symbol="T_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "slack_tension",
                "Tension on the slack side.",
                unit="kN",
                symbol="T_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pulley_diameter",
                "Diameter over the lagging.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("belt_width", "Width of the belt.", unit="mm", symbol="B", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "wrap", "Angle of wrap.", unit="deg", symbol="α", hard_min=0.0, hard_min_exclusive=True, hard_max=720.0
            ),
            Param(
                "friction",
                "Friction factor between belt and pulley.",
                symbol="μ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "lagging_thickness",
                "Thickness of the lagging.",
                unit="mm",
                symbol="t_l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lagging_shear_modulus",
                "Shear modulus of the lagging.",
                unit="MPa",
                symbol="G_l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pressure_limit",
                "Greatest pressure.",
                unit="MPa",
                symbol="p_lim",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("tight_pressure", "Pressure where the tight side meets the pulley.", "MPa", "p_1"),
            Output("slack_pressure", "Pressure at the slack side.", "MPa", "p_2"),
            Output("mean_pressure", "Pressure from the mean tension.", "MPa", "p_m"),
            Output("mean_shear", "Mean shear stress over the whole wrap.", "MPa", "τ_m"),
            Output("greatest_shear", "Greatest shear stress, at the tight end of the creep arc.", "MPa", "τ_max"),
            Output("creep_arc", "Arc on which the belt creeps.", "deg", "α_s"),
            Output("rest_arc", "Arc in reserve against slip.", "deg", "α_r"),
            Output("lagging_shift", "Greatest shift of the lagging surface.", "mm", "u_l"),
            Output("effective_pull", "Pull that the pulley passes on.", "kN", "F_U"),
        ),
        formulas=(
            "p = 2·T/(D·B)",
            "τ_m = 2·(T_1 − T_2)/(D·B·α)",
            "α_s = ln(T_1/T_2)/μ, τ_max = μ·p_1",
            "u_l = τ_max·t_l/G_l",
        ),
        assumptions=(
            "The tension is even over the width.",
            "The belt creeps only on the arc where its tension changes, and friction is fully used there.",
        ),
        limitations=(
            "Pressure at belt edges, at joints and on the ribs of grooved lagging is higher: divide by the share of the surface that carries.",
            "The bending of belt and lagging is not covered.",
            "A soft lagging spreads the shear, so the true peak is lower.",
        ),
        sources=(WRAP_PRESSURE,),
        related=(
            "mechanical/Z-3001",
            "mechanical/Z-4103",
            "mechanical/Z-2106",
        ),
        formula=_formula,
    )
)
