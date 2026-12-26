"""mechanical/Y-7305 — compression moulding: closing force and time."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import SQUEEZE, round_area, scope_error

CALC_ID = "mechanical/Y-7305"


def _formula(v, ctx):
    first, last = v["start_height"] / 1000.0, v["final_height"] / 1000.0
    if last >= first:
        raise scope_error(CALC_ID, "the charge is not pressed lower.", "Check the heights.")
    if (v["closing_speed"] is None) == (v["force"] is None):
        raise CalcError("invalid_value", f"{CALC_ID}: give closing_speed or force, one of them.", hint="Leave one out.")
    volume = v["charge_volume"] / 1e6
    # force over speed at the end, N·s/m
    drag = 3.0 * v["viscosity"] * volume**2 / (2.0 * math.pi * last**5)
    if v["force"] is not None:
        force = 1000.0 * v["force"]
        speed = force / drag
        time = drag * last / (4.0 * force) * (1.0 - (last / first) ** 4)
    else:
        speed = v["closing_speed"] / 1000.0
        force = drag * speed
        time = (first - last) / speed
    diameter = math.sqrt(4.0 * volume / (math.pi * last))
    if diameter < 10.0 * last:
        ctx.warn("thick_disc", "The disc is less than ten times as wide as high; the formula gives only a rough value.")
    mean = force / round_area(diameter)
    return {
        "end_force": force / 1000.0,
        "closing_time": time,
        "final_diameter": 1000.0 * diameter,
        "mean_pressure": mean / 1e6,
        "peak_pressure": 2.0 * mean / 1e6,
        "end_speed": 1000.0 * speed,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Compression moulding: closing force and time",
        version="1.0.0",
        summary="Force to press a round charge of plastic or compound to its final thickness at a given speed, or the time with a constant force, from the squeeze flow of a viscous disc.",
        keywords=(
            "compression moulding",
            "squeeze flow",
            "closing force",
            "Stefan equation",
            "压缩模塑",
            "模压",
            "合模力",
            "挤压流动",
        ),
        inputs=(
            Param(
                "charge_volume",
                "Volume of the charge.",
                unit="cm**3",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "start_height", "Height of the charge.", unit="mm", symbol="h_0", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("final_height", "Height at the end.", unit="mm", symbol="h_1", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "viscosity",
                "Viscosity of the compound.",
                unit="Pa*s",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "closing_speed",
                "Speed of the platen at the end; leave out if the force is given.",
                unit="mm/s",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "force",
                "Constant closing force; leave out if the speed is given.",
                unit="kN",
                symbol="F",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("end_force", "Force at the end of the stroke.", "kN", "F_e"),
            Output("closing_time", "Closing time, with constant force or constant speed.", "s", "t"),
            Output("final_diameter", "Diameter at the end.", "mm", "D"),
            Output("mean_pressure", "Mean pressure at the end.", "MPa", "p_m"),
            Output("peak_pressure", "Pressure in the middle at the end.", "MPa", "p_max"),
            Output("end_speed", "Speed at the end.", "mm/s", "v_e"),
        ),
        formulas=(
            "F = 3·η·V²·v/(2·π·h⁵)",
            "t = 3·η·V²/(8·π·F)·(1/h_1⁴ − 1/h_0⁴) at constant force",
            "D = √(4·V/(π·h_1)), p_m = 4·F/(π·D²), p_max = 2·p_m",
        ),
        assumptions=(
            "The compound is Newtonian, sticks to both platens and keeps its temperature.",
            "The disc is free at its edge and does not reach the wall of the mould before the end.",
        ),
        limitations=(
            "Compounds that slip on the hot mould need far less force.",
            "After the mould is full the pressure is set by the press and not by the flow.",
            "Shear thinning makes the force grow less steeply with the speed.",
        ),
        sources=(SQUEEZE,),
        related=(
            "mechanical/Y-7103",
            "mechanical/Y-6003",
        ),
        formula=_formula,
    )
)
