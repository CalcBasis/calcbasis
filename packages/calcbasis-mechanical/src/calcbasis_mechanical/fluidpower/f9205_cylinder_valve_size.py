"""mechanical/F-9205 — valve size for the speed of a pneumatic cylinder."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS
from ._oil import ATMOSPHERE, positive
from ._pneumatic import AIR_BORE, AIR_PRESSURE, AIR_ROD
from .f9201_pneumatic_valve_flow import ISO6358_PREVIEW, MATHWORKS_ISO6358

CALC_ID = "mechanical/F-9205"


def _formula(v, ctx):
    bore, rod = v["bore_diameter"], v["rod_diameter"] if v["work"] == "pull" else 0.0
    if rod >= bore:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the rod must be thinner than the bore. No result is returned.",
            hint="Check that bore and rod were not swapped.",
        )
    supply = v["supply_pressure"] + v["atmospheric_pressure"]
    inside = supply - v["valve_pressure_drop"]
    if v["valve_pressure_drop"] >= v["supply_pressure"]:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the pressure drop of the valve uses up the whole supply pressure. No result is returned.",
            hint="Allow a smaller pressure drop, often about 1 bar or less.",
        )
    area = math.pi * (bore**2 - rod**2) / 400.0
    speed = v["stroke"] / v["stroke_time"] / 1000.0
    flow = 6.0 * area * speed * inside
    b, ratio = v["critical_pressure_ratio"], inside / supply
    share = 1.0 if ratio <= b else math.sqrt(1.0 - ((ratio - b) / (1.0 - b)) ** 2)
    return {
        "required_conductance": flow / (60.0 * supply * share),
        "air_flow": flow,
        "cylinder_speed": speed,
        "pressure_ratio": ratio,
        "flow_share": share,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pneumatic valve size for a cylinder stroke time",
        version="1.0.0",
        summary=(
            "Sonic conductance C a valve with its fittings and tubes needs so that a pneumatic cylinder makes its "
            "stroke in a given time, from the bore, the stroke, the supply pressure and the pressure drop you allow "
            "(ISO 6358 flow equation)."
        ),
        keywords=(
            "pneumatic valve sizing",
            "cylinder speed",
            "stroke time",
            "sonic conductance",
            "valve for cylinder",
            "ISO 6358",
            "air cylinder valve",
            "气缸选阀",
            "电磁阀选型",
            "气缸速度",
            "行程时间",
            "声速流导",
        ),
        inputs=(
            AIR_BORE,
            AIR_ROD,
            Param("work", "push fills the piston side, pull the rod side.", kind="choice", choices=("push", "pull")),
            positive("stroke", "Stroke of the cylinder.", "mm", "H"),
            positive("stroke_time", "Time for the stroke, without the delay of the valve.", "s", "t"),
            AIR_PRESSURE,
            positive(
                "valve_pressure_drop",
                "Pressure drop allowed over the valve and the tube while the cylinder moves.",
                "bar",
                "Δp",
            ),
            Param(
                "critical_pressure_ratio",
                "Critical pressure ratio b of the valve from its data sheet.",
                symbol="b",
                hard_min=0.0,
                hard_max=0.99,
                soft_max=0.53,
                range_reason="0.528 is the value of an ideal nozzle; valves lie below it",
            ),
            ATMOSPHERE,
        ),
        outputs=(
            Output("required_conductance", "Sonic conductance the valve needs.", "L/(s*bar)", "C"),
            Output("air_flow", "Flow as free air (20 °C, 1 bar) during the stroke.", "L/min", "Q"),
            Output("cylinder_speed", "Mean speed of the piston.", "m/s", "v"),
            Output("pressure_ratio", "Absolute pressure in the cylinder over supply.", "1", "r", True),
            Output("flow_share", "Flow over the choked flow.", "1", "ψ", True),
        ),
        formulas=(
            "v = H/t",
            "p_2 = p + p_atm − Δp",
            "Q = A·v·p_2/(1 bar), A = π·(D² − d²)/4, d = 0 when pushing",
            "r = p_2/(p + p_atm)",
            "ψ = 1 for r ≤ b, √(1 − ((r − b)/(1 − b))²) for r > b",
            "C = Q/((p + p_atm)·ψ)",
        ),
        assumptions=(
            "The piston runs at constant speed with a constant pressure behind it; the air stays at 20 °C.",
            "The subsonic index is 0.5.",
        ),
        limitations=(
            "The exhaust side must let the air out as fast; with a throttle there it sets the speed.",
            "Valve, fittings and tube share the C found here; one after the other they pass less than each alone.",
            "Starting and stopping need more time than the constant speed counted here.",
        ),
        sources=(MECHANICS, MATHWORKS_ISO6358, ISO6358_PREVIEW),
        related=("mechanical/F-9201", "mechanical/F-9102", "mechanical/F-9103"),
        formula=_formula,
    )
)
