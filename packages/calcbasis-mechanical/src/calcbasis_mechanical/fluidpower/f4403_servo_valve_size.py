"""mechanical/F-4403 — rated flow of a servo or proportional valve for a load and a speed."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS, pressure
from ._oil import positive
from ._throttle import MOOG_VALVES, rated_drop

CALC_ID = "mechanical/F-4403"


def _formula(v, ctx):
    supply = v["supply_pressure"] - v["return_pressure"]
    area = v["piston_area"]
    load = 100.0 * v["load"] / area
    if load >= supply:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the load needs {load:.4g} bar and only {supply:.4g} bar are there. No result is returned.",
            hint=f"The piston area must be well above {100.0 * v['load'] / supply:.4g} cm²." if supply > 0 else None,
        )
    if load > 2.0 * supply / 3.0 * (1.0 + 1e-9):
        ctx.warn(
            "load_pressure_high",
            f"The load takes {load / supply:.0%} of the pressure. Keep it below two thirds so that the valve can still "
            "steer the drive; take a larger area or a higher pressure.",
        )
    flow = 6.0 * area * v["speed"]
    law = math.sqrt(v["rated_pressure_drop"] / (supply - load))
    out = {
        "required_rated_flow": (1.0 + v["flow_margin"]) * flow * law,
        "load_flow": flow,
        "load_pressure": load,
        "no_load_flow": flow * math.sqrt(supply / (supply - load)),
        "advised_area": 150.0 * v["load"] / supply,
    }
    chosen = v["chosen_rated_flow"]
    if chosen is not None:
        opening = flow * law / chosen
        out["opening_at_speed"] = opening
        if opening > 1.0 + 1e-9:
            ctx.warn("valve_too_small", "The chosen valve does not reach the speed even when it is fully open.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Servo or proportional valve size for a cylinder",
        version="1.0.0",
        summary=(
            "Rated flow a servo or proportional valve needs to move a load at its greatest speed: load pressure from "
            "force and area, flow from area and speed, and the square-root law for the pressure left to the valve. "
            "With the piston area that keeps the load pressure at two thirds of the supply."
        ),
        keywords=(
            "servo valve sizing",
            "proportional valve sizing",
            "valve selection",
            "rated flow",
            "servo cylinder",
            "motion control",
            "load pressure",
            "伺服阀选型",
            "比例阀选型",
            "额定流量",
            "伺服油缸",
            "阀规格",
        ),
        inputs=(
            Param(
                "load",
                "Greatest force at the greatest speed: load, acceleration and friction together.",
                unit="kN",
                symbol="F",
                hard_min=0.0,
            ),
            positive("speed", "Greatest speed under this load.", "m/s", "v"),
            positive("piston_area", "Area of the side that is under pressure in this movement.", "cm**2", "A"),
            pressure("supply_pressure", "Pressure at port P of the valve.", "p_s"),
            rated_drop(
                "Pressure drop over both edges at which the maker rates the valve: often 70 bar for servo valves and "
                "10 bar for proportional valves."
            ),
            pressure(
                "return_pressure",
                "Pressure at port T.",
                "p_t",
                required=False,
                default=0.0,
                default_reason="return line without resistance",
            ),
            Param(
                "flow_margin",
                "Margin on the flow for control; between 0 and 1, or in percent with the unit %.",
                symbol="x",
                required=False,
                default=0.1,
                default_reason="10 %, as in the Moog selection guide",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive(
                "chosen_rated_flow",
                "Rated flow of the valve taken from a catalogue at the same rated pressure drop.",
                "L/min",
                "Q_c",
                required=False,
            ),
        ),
        outputs=(
            Output("required_rated_flow", "Smallest rated flow, with the margin.", "L/min", "Q_N"),
            Output("load_flow", "Flow at the greatest speed.", "L/min", "Q_L"),
            Output("load_pressure", "Pressure the load takes.", "bar", "p_L"),
            Output("no_load_flow", "Flow the same opening would pass without load.", "L/min", "Q_0"),
            Output("advised_area", "Smallest area for a load pressure of two thirds of the supply.", "cm**2", "A_min"),
            Output("opening_at_speed", "Opening of the chosen valve at the greatest speed.", "1", "y"),
        ),
        formulas=(
            "p_L = F/A",
            "Q_L = A·v",
            "Q_N = (1 + x)·Q_L·√(Δp_N/(p_s − p_t − p_L))",
            "Q_0 = Q_L·√((p_s − p_t)/(p_s − p_t − p_L))",
            "A_min = 3·F/(2·(p_s − p_t))",
            "y = Q_L/Q_c·√(Δp_N/(p_s − p_t − p_L))",
        ),
        assumptions=(
            "Equal flows at A and B, as with an equal-area cylinder. For a single-rod cylinder check each direction "
            "with its own area.",
        ),
        limitations=(
            "The dynamics are not checked: the natural frequency of the drive (mechanical/F-8301) and the frequency "
            "response of the valve decide how fast it can be controlled.",
            "The outlet edge of a single-rod cylinder adds a back pressure that is not counted.",
        ),
        sources=(MOOG_VALVES, MECHANICS),
        related=("mechanical/F-4402", "mechanical/F-8301", "mechanical/F-3009"),
        formula=_formula,
    )
)
