"""mechanical/M-7206 — brake torque, stopping time and stopping distance."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive

CALC_ID = "mechanical/M-7206"

ROTATION = Source(
    title="Slowing down of a rotating mass with constant torques",
    license_status="own_derivation",
    note="J·dω/dt = T_L − T_b, with a delay in which only the load torque acts. Moving masses are added to the inertia "
    "by equal kinetic energy.",
)


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, "brake_torque", "stopping_time", "stopping_turns")
    omega, load, delay = v["speed"] * math.pi / 30.0, v["load_torque"], v["delay"]
    travel = None if v["travel_per_turn"] is None else v["travel_per_turn"] / 1000.0
    inertia = v["inertia"]
    if v["moving_mass"]:
        if travel is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: moving_mass needs travel_per_turn.",
                hint="Give the distance that the mass moves in one turn of the brake shaft.",
            )
        inertia += v["moving_mass"] * (travel / (2.0 * math.pi)) ** 2
    start = omega + load / inertia * delay
    if start <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the load stops the shaft before the brake closes.",
            hint="No brake is needed for stopping. Use a shorter delay or a smaller opposing load torque.",
        )
    before = (omega + start) / 2.0 * delay
    if given == "brake_torque":
        brake = v["brake_torque"]
        if brake <= load * (1.0 + 1e-12):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the brake torque of {brake:g} N·m does not stop a load that drives with {load:g} N·m.",
                hint="The brake torque has to be larger than the load torque, with a good reserve.",
            )
        time = inertia * start / (brake - load)
    else:
        if given == "stopping_time":
            time = v["stopping_time"] - delay
            what = "time"
        else:
            time = 2.0 * (v["stopping_turns"] * 2.0 * math.pi - before) / start
            what = "way"
        if time <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the whole stopping {what} is used up before the brake closes.",
                hint="Allow a longer stop or shorten the delay.",
            )
        brake = load + inertia * start / time
        if brake <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the load alone stops the shaft faster than wanted.",
                hint="No brake torque is needed. Ask for a shorter stop.",
            )
    angle = start * time / 2.0
    turns = (before + angle) / (2.0 * math.pi)
    result = {
        "torque_of_brake": brake,
        "rated_torque": brake * v["service_factor"],
        "total_time": delay + time,
        "braking_time": time,
        "total_turns": turns,
        "friction_work": brake * angle / 1000.0,
        "peak_power": brake * start / 1000.0,
        "kinetic_energy": inertia * omega**2 / 2000.0,
        "speed_at_closing": start * 30.0 / math.pi,
        "total_inertia": inertia,
    }
    if travel is not None:
        result["stopping_distance"] = turns * travel
        result["deceleration"] = start / time * travel / (2.0 * math.pi)
    if load > 0.0:
        result["holding_reserve"] = brake / load
        if brake < 1.5 * load:
            ctx.warn(
                "small_reserve",
                f"The brake torque is only {brake / load:.3g} times the load torque. If the friction falls, the load runs away.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Brake sizing: torque, stopping time and distance",
        version="1.0.0",
        summary=(
            "Brake torque for a wanted stop, or time, turns and distance with a given brake, with the friction work, for shafts, "
            "hoists and moving masses."
        ),
        keywords=(
            "brake sizing",
            "stopping time",
            "stopping distance",
            "braking torque",
            "制动器选型",
            "制动力矩",
            "制动时间",
            "制动距离",
        ),
        inputs=(
            positive("speed", "Speed of the brake shaft when the stop begins.", "rpm", "n"),
            positive("inertia", "Moment of inertia of all rotating parts, at the brake shaft.", "kg*m**2", "J"),
            Param(
                "moving_mass",
                "Mass that moves in a line, such as a trolley or a hoisted load. Needs travel_per_turn.",
                unit="kg",
                symbol="m",
                default=0.0,
                default_reason="no mass moving in a line",
                hard_min=0.0,
            ),
            positive(
                "travel_per_turn",
                "Distance that the load moves in one turn of the brake shaft.",
                "mm",
                "u",
                required=False,
            ),
            Param(
                "load_torque",
                "Load torque at the brake shaft. Positive: it drives, like a load being lowered. Negative: it helps to stop, "
                "like friction.",
                unit="N*m",
                symbol="T_L",
                default=0.0,
                default_reason="only inertia",
            ),
            Param(
                "delay",
                "Time from the signal until the brake acts, with the motor off.",
                unit="s",
                symbol="t_d",
                default=0.0,
                default_reason="brake acts at once",
                hard_min=0.0,
            ),
            positive(
                "brake_torque",
                "Torque of the brake. Give this, stopping_time or stopping_turns.",
                "N*m",
                "T_b",
                required=False,
            ),
            positive("stopping_time", "Wanted time from the signal to rest.", "s", "t", required=False),
            positive(
                "stopping_turns", "Wanted turns of the brake shaft from the signal to rest.", None, "N", required=False
            ),
            positive(
                "service_factor",
                "Factor from the calculated to the rated torque of the brake.",
                None,
                "K",
                required=False,
                default=1.0,
                default_reason="no reserve; follow the maker or the rules for the machine",
            ),
        ),
        outputs=(
            Output("torque_of_brake", "Brake torque.", "N*m", "T_b"),
            Output("rated_torque", "Brake torque with the service factor.", "N*m", "T_n"),
            Output("total_time", "Time from the signal to rest.", "s", "t"),
            Output("braking_time", "Time in which the brake rubs.", "s", "t_b"),
            Output("total_turns", "Turns of the brake shaft from the signal to rest.", "1", "N"),
            Output("stopping_distance", "Distance of the load from the signal to rest.", "m", "s"),
            Output("deceleration", "Deceleration of the load.", "m/s**2", "a"),
            Output("friction_work", "Heat produced in the brake in one stop.", "kJ", "W"),
            Output("peak_power", "Friction power when the brake closes.", "kW", "P_max"),
            Output("kinetic_energy", "Energy of motion at the start.", "kJ", "E_k"),
            Output("speed_at_closing", "Speed when the brake closes.", "rpm", "n_1"),
            Output("total_inertia", "Moment of inertia with the moving mass.", "kg*m**2", "J_t"),
            Output("holding_reserve", "Brake torque over the driving load torque.", "1", "S"),
        ),
        formulas=(
            "J_t = J + m·(u/(2·π))², ω = π·n/30",
            "ω_1 = ω + T_L·t_d/J_t, n_1 = 30·ω_1/π",
            "t_b = J_t·ω_1/(T_b − T_L), t = t_d + t_b",
            "2·π·N = (ω + ω_1)·t_d/2 + ω_1·t_b/2, s = N·u",
            "W = T_b·ω_1·t_b/2, P_max = T_b·ω_1, E_k = J_t·ω²/2",
            "a = ω_1·u/(2·π·t_b), S = T_b/T_L, T_n = K·T_b",
        ),
        assumptions=("Constant torques, a brake that reaches its torque at once after the delay, and stiff shafts.",),
        limitations=(
            "Safety rules for hoists, lifts and vehicles ask for their own reserves; they are not applied here.",
            "Backlash and soft shafts or ropes give higher peak loads.",
        ),
        sources=(ROTATION,),
        related=("mechanical/M-7201", "mechanical/M-7204", "mechanical/M-7207"),
        formula=_formula,
    )
)
