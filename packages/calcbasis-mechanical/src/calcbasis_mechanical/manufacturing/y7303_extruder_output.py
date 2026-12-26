"""mechanical/Y-7303 — output of a plastics extruder (metering zone and die)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SCREW_FLOW, need, reject_unused, scope_error

CALC_ID = "mechanical/Y-7303"


def _formula(v, ctx):
    size, deep, angle = v["screw_diameter"], v["channel_depth"], math.radians(v["helix_angle"])
    if deep > 0.5 * size:
        raise scope_error(CALC_ID, "the channel is deeper than half the screw.", "Check the depth.")
    if deep > 0.1 * size:
        ctx.warn("deep_channel", "The channel is deep; the formula for flat plates gives too much output.")
    turns = v["screw_speed"] / 60.0
    drag = 0.5 * math.pi**2 * size**2 * turns * deep * math.sin(angle) * math.cos(angle)  # mm³/s
    # back flow per MPa; viscosity in MPa·s
    viscosity = v["viscosity"] / 1e6
    back = math.pi * size * deep**3 * math.sin(angle) ** 2 / (12.0 * viscosity * v["metering_length"])
    hole = ("die_diameter", "die_length")
    if v["head_pressure"] is not None:
        reject_unused(CALC_ID, v, hole, "a given pressure")
        pressure = v["head_pressure"]
    else:
        need(CALC_ID, v, hole, "the working point without head_pressure")
        die = math.pi * v["die_diameter"] ** 4 / (128.0 * viscosity * v["die_length"])
        pressure = drag / (back + die)
    output = drag - back * pressure
    if output <= 0.0:
        raise scope_error(CALC_ID, "the screw cannot reach this pressure.", "Lower the pressure or the channel depth.")
    return {
        "output": output / 1000.0,
        "mass_output": 3.6 * output / 1000.0 * v["melt_density"],
        "working_pressure": pressure,
        "drag_flow": drag / 1000.0,
        "pressure_flow": back * pressure / 1000.0,
        "closed_pressure": drag / back,
        "shear_rate": math.pi * size * turns / deep,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Output of a plastics extruder (metering zone and die)",
        version="1.0.0",
        summary="Drag flow, pressure flow and output of the metering zone of a single screw for a given head pressure or with a round die, the pressure at the working point and the shear rate in the channel.",
        keywords=(
            "extruder output",
            "metering zone",
            "drag flow",
            "screw",
            "die",
            "挤出机产量",
            "计量段",
            "拖曳流",
            "螺杆挤出",
            "挤出量",
        ),
        inputs=(
            Param(
                "screw_diameter",
                "Outside diameter of the screw.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("screw_speed", "Speed of the screw.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "channel_depth",
                "Depth of the channel in the metering zone.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "metering_length",
                "Length of the metering zone along the axis.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "helix_angle",
                "Helix angle of the flight.",
                unit="deg",
                symbol="φ",
                required=False,
                default=17.66,
                default_reason="lead equal to diameter",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
            ),
            Param(
                "viscosity", "Viscosity of the melt.", unit="Pa*s", symbol="η", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "head_pressure",
                "Pressure at the end of the screw; leave out if a die is given.",
                unit="MPa",
                symbol="p",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "die_diameter",
                "Diameter of the hole of a round die.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "die_length",
                "Length of this hole.",
                unit="mm",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "melt_density",
                "Density of the melt.",
                unit="g/cm**3",
                symbol="ρ_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("output", "Output.", "cm**3/s", "Q"),
            Output("mass_output", "Output by mass.", "kg/hour", "m_h"),
            Output("working_pressure", "Pressure at the end of the screw.", "MPa", "p_w"),
            Output("drag_flow", "Flow without pressure.", "cm**3/s", "Q_d"),
            Output("pressure_flow", "Flow back caused by the pressure.", "cm**3/s", "Q_p"),
            Output("closed_pressure", "Pressure with the die closed.", "MPa", "p_0"),
            Output("shear_rate", "Shear rate in the channel.", "1/s", "γ"),
        ),
        formulas=(
            "Q = Q_d − Q_p, Q_d = π²·D²·N·h·sin φ·cos φ/2",
            "Q_p = π·D·h³·sin² φ·p/(12·η·L)",
            "die: Q = π·d⁴·p/(128·η·l)",
            "γ = π·D·N/h",
        ),
        assumptions=(
            "The melt fills the metering zone, is Newtonian and has one temperature.",
            "The flights are thin and tight; the width of the channel is large compared with its depth.",
        ),
        limitations=(
            "Real melts thin with shear: use the viscosity at the shear rate given, and expect the die to need its own value.",
            "Feeding and melting may limit the output before the metering zone does.",
            "The entrance of the die adds pressure.",
        ),
        sources=(SCREW_FLOW,),
        related=(
            "mechanical/Y-7204",
            "mechanical/Y-7304",
        ),
        formula=_formula,
    )
)
