"""mechanical/F-9215 — pneumatic cylinder with exhaust throttle."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._air import KELVIN, gauge
from ._common import BORE, ROD, ROD_FITS, areas, exactly_one
from ._oil import ATMOSPHERE, positive
from .f9201_pneumatic_valve_flow import ISO6358_PREVIEW, MATHWORKS_ISO6358, T_REF

CALC_ID = "mechanical/F-9215"

STEADY = Source(
    title="CalcBasis derivation: steady speed of a pneumatic cylinder with a throttled exhaust",
    license_status="own_derivation",
    note="The balance of forces gives the pressure in front of the throttle, and the air the piston pushes out must pass "
    "the throttle. While the throttle is choked the pressure drops out of the speed.",
)


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, ("sonic_conductance", "wanted_speed"), "Throttle, or the speed it should give.")
    piston, ring, rod = areas(v["bore_diameter"], v["rod_diameter"])  # cm²
    patm = v["atmospheric_pressure"]
    supply = v["supply_pressure"] + patm
    load = v["load_force"] / 10.0  # bar·cm²
    if v["direction"] == "extend":
        exhaust, area = (supply * piston - patm * rod - load) / ring, ring
    else:
        exhaust, area = (supply * ring + patm * rod - load) / piston, piston
    if exhaust <= patm:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the load leaves no pressure in front of the throttle, so the cylinder does not run steadily. No "
            "result is returned.",
            hint="Use a larger bore or a higher pressure, or check the direction.",
        )
    ratio, b = patm / exhaust, v["critical_pressure_ratio"]
    share = 1.0 if ratio <= b else math.sqrt(1.0 - ((ratio - b) / (1.0 - b)) ** 2)
    # L/(s·bar) x 1 bar / cm² = 10 m/s
    unit = 10.0 * share * math.sqrt((v["air_temperature"] + KELVIN) / T_REF) / area
    if given == "sonic_conductance":
        conductance, speed = v["sonic_conductance"], unit * v["sonic_conductance"]
    else:
        conductance, speed = v["wanted_speed"] / unit, v["wanted_speed"]
    out = {
        "piston_speed": speed,
        "conductance": conductance,
        "exhaust_pressure": exhaust - patm,
        "pressure_ratio": ratio,
        "flow_share": share,
    }
    if v["stroke"] is not None:
        out["stroke_time"] = v["stroke"] / 1000.0 / speed
    if ratio > b:
        ctx.warn(
            "speed_depends_on_load",
            "The throttle is not choked: the speed changes with the load. Use a larger bore or a higher pressure for an "
            "even speed.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pneumatic cylinder speed with exhaust throttling (meter-out)",
        version="1.0.0",
        summary=(
            "Steady speed of a pneumatic cylinder whose exhaust air is throttled, the pressure in front of the "
            "throttle, and the flow capacity C that a wanted speed needs. It shows when the speed stays the same "
            "although the load changes."
        ),
        keywords=(
            "meter-out pneumatic",
            "exhaust flow control",
            "pneumatic cylinder speed control",
            "one-way flow control valve",
            "speed controller cylinder",
            "排气节流",
            "气缸调速",
            "单向节流阀 气缸速度",
            "气缸速度控制",
            "调速阀 C 值",
        ),
        inputs=(
            BORE,
            ROD,
            Param(
                "direction",
                "extend: the rod side is throttled. retract: the piston side is throttled.",
                kind="choice",
                choices=("extend", "retract"),
            ),
            gauge("supply_pressure", "Pressure on the driving side.", "p_1"),
            Param(
                "load_force",
                "Load with friction, against the movement; negative when it pulls along.",
                unit="N",
                symbol="F",
            ),
            positive(
                "sonic_conductance",
                "Sonic conductance C of throttle, tube and valve together, see mechanical/F-9206.",
                "L/(s*bar)",
                "C",
                required=False,
            ),
            positive("wanted_speed", "Speed wanted, to get the C.", "m/s", "v_w", required=False),
            Param(
                "critical_pressure_ratio",
                "Critical pressure ratio b from the data sheet.",
                symbol="b",
                hard_min=0.0,
                hard_max=0.99,
                soft_max=0.53,
                range_reason="0.528 is the value of an ideal nozzle; valves lie below it",
            ),
            positive("stroke", "Stroke, to get the time.", "mm", "s", required=False),
            Param(
                "air_temperature",
                "Temperature of the air.",
                unit="degC",
                symbol="T",
                required=False,
                default=20.0,
                default_reason="reference temperature of ISO 6358",
                hard_min=-KELVIN,
                hard_min_exclusive=True,
                soft_min=-20.0,
                soft_max=80.0,
                range_reason="usual limits of pneumatic components; check the unit",
            ),
            ATMOSPHERE,
        ),
        checks=(ROD_FITS,),
        outputs=(
            Output("piston_speed", "Steady speed of the piston.", "m/s", "v"),
            Output("conductance", "Sonic conductance used or needed.", "L/(s*bar)", "C_e"),
            Output("exhaust_pressure", "Gauge pressure in front of the throttle.", "bar", "p_2"),
            Output("stroke_time", "Time of the stroke at this speed.", "s", "t"),
            Output("pressure_ratio", "Atmosphere over the absolute pressure in front of the throttle.", "1", "r"),
            Output("flow_share", "Flow over the choked flow; 1 means that the load has no influence.", "1", "ψ"),
        ),
        formulas=(
            "A_1 = π·D²/4, A_2 = π·(D² − d²)/4, P_1 = p_1 + p_atm",
            "extend: P_2 = [P_1·A_1 − p_atm·(A_1 − A_2) − F]/A_2, A = A_2",
            "retract: P_2 = [P_1·A_2 + p_atm·(A_1 − A_2) − F]/A_1, A = A_1",
            "p_2 = P_2 − p_atm, r = p_atm/P_2",
            "ψ = 1 for r ≤ b, else ψ = √{1 − [(r − b)/(1 − b)]²}",
            "v = C_e·ψ·(1 bar)/A·√[(T + 273.15)/293.15], t = s/v",
        ),
        assumptions=(
            ("The driving side keeps the supply pressure, and the piston has settled to its speed."),
            ("The air in front of the throttle has the given temperature."),
        ),
        limitations=(
            (
                "At the start the piston moves faster until the pressure in front of the throttle has built up, "
                "above all when that side was vented."
            ),
            ("Short strokes never reach the steady speed; see mechanical/F-9205."),
        ),
        sources=(
            STEADY,
            ISO6358_PREVIEW,
            MATHWORKS_ISO6358,
        ),
        related=(
            "mechanical/F-9205",
            "mechanical/F-9206",
            "mechanical/F-9201",
            "mechanical/F-9104",
        ),
        formula=_formula,
    )
)
