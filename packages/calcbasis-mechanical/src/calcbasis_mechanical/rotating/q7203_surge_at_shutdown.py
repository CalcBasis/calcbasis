"""mechanical/Q-7203 — surge of a compressor when its driver trips."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BOTROS, COASTDOWN, scope_error

CALC_ID = "mechanical/Q-7203"


def _formula(v, ctx):
    if v["surge_head"] <= v["head"]:
        raise scope_error(CALC_ID, "the machine is already at its surge limit.", "Give the largest head at this speed.")
    turning = v["inertia"] * (math.pi * v["speed"] / 30.0) ** 2 / 1000.0  # kJ, twice the kinetic energy
    power = v["mass_flow"] / 3600.0 * v["head"] / v["efficiency"]
    ratio = math.sqrt(v["head"] / v["surge_head"])
    time = turning / power * (1.0 / ratio - 1.0)
    response = v["valve_delay"] / 1000.0 + v["path_length"] / v["sound_speed"]
    if response <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the recycle needs some time.", hint="Give valve_delay or path_length."
        )
    number = turning / (v["surge_mass_flow"] / 3600.0 * v["surge_head"] * response)
    out = {
        "time_to_surge": 1000.0 * time,
        "response_time": 1000.0 * response,
        "time_reserve": 1000.0 * (time - response),
        "surge_speed_ratio": ratio,
        "inertia_number": number,
        "needed_inertia": v["inertia"] * response / time,
        "longest_path": max(0.0, (time - v["valve_delay"] / 1000.0) * v["sound_speed"]),
        "power": power,
    }
    if time < response:
        ctx.warn(
            "surge", "Surge comes before the recycle helps: shorten the way or the delay, or add a hot gas bypass."
        )
    if number < 30.0:
        ctx.warn(
            "short_recycle",
            "The inertia number is below 30: a short recycle of its own is needed besides the cooled one.",
        )
    elif number <= 100.0:
        ctx.warn("simulate", "The inertia number is between 30 and 100: simulate the trip in detail.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Surge of a compressor when its driver trips",
        version="1.0.0",
        summary="Time from the trip of the driver until a centrifugal compressor reaches surge, from the inertia of the train, the power and the head, compared with the time until the recycle valve brings relief, and the inertia number that tells whether a short hot recycle is needed.",
        keywords=(
            "emergency shutdown surge",
            "inertia number",
            "coastdown",
            "hot gas bypass",
            "recycle valve delay",
            "停机喘振",
            "惯量数",
            "惰走",
            "热旁通",
            "紧急停车",
        ),
        inputs=(
            Param(
                "inertia",
                "Moment of inertia of compressor and driver, at the speed of the compressor.",
                unit="kg*m**2",
                symbol="I",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed at the trip.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "mass_flow", "Mass flow at the trip.", unit="kg/hour", symbol="m", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "head",
                "Work given to the gas, isentropic or polytropic, at the trip.",
                unit="kJ/kg",
                symbol="H_o",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "efficiency",
                "Efficiency for this work.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "surge_head",
                "The same work at the surge limit, at the speed of the trip.",
                unit="kJ/kg",
                symbol="H_so",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "surge_mass_flow",
                "Mass flow at the surge limit, at the speed of the trip.",
                unit="kg/hour",
                symbol="m_so",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "valve_delay",
                "Time from the trip until the recycle valve begins to pass gas.",
                unit="ms",
                symbol="t_v",
                hard_min=0.0,
            ),
            Param(
                "path_length",
                "Way of the pressure wave from the valve to the compressor.",
                unit="m",
                symbol="L",
                hard_min=0.0,
            ),
            Param(
                "sound_speed",
                "Speed of sound in the gas.",
                unit="m/s",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("time_to_surge", "Time from the trip to surge.", "ms", "t_s"),
            Output("response_time", "Time until the wave from the valve arrives.", "ms", "τ"),
            Output("time_reserve", "Time to surge less the response time.", "ms", "Δt"),
            Output("surge_speed_ratio", "Speed at which surge begins over the speed at the trip.", "1", "n_s"),
            Output("inertia_number", "Inertia number.", "1", "N_I"),
            Output("needed_inertia", "Moment of inertia with which surge would just be avoided.", "kg*m**2", "I_n"),
            Output("longest_path", "Longest way from the valve with which surge would just be avoided.", "m", "L_m"),
            Output("power", "Power given to the gas at the trip.", "kW", "P"),
        ),
        formulas=(
            "n_s = √(H_o/H_so), P = m·H_o/η",
            "I·ω·dω/dt = −P·(ω/ω_o)³, t_s = I·ω_o²/P·(1/n_s − 1)",
            "τ = t_v + L/a, N_I = I·ω_o²/(m_so·H_so·τ)",
        ),
        assumptions=(
            "The driver gives no power after the trip.",
            "The pressures on both sides stay as they were until the wave of the valve arrives.",
            "Head, flow and power follow the similarity laws of the speed.",
        ),
        limitations=(
            "In reality the head falls a little with the flow, so surge comes somewhat later than calculated here.",
            "Gas turbines give some power for a moment, which helps too.",
            "Between the limits of the inertia number only a dynamic simulation gives the answer.",
        ),
        sources=(
            BOTROS,
            COASTDOWN,
        ),
        related=(
            "mechanical/Q-7201",
            "mechanical/Q-7202",
            "mechanical/Q-7209",
            "mechanical/P-336",
        ),
        formula=_formula,
    )
)
