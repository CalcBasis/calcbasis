"""mechanical/Q-9105 — heat of motor starts and starts per hour."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import STARTING_HEAT, scope_error

CALC_ID = "mechanical/Q-9105"


def _formula(v, ctx):
    motor, load = v["motor_torque"], v["load_torque"]
    if load >= 0.98 * motor:
        raise scope_error(
            CALC_ID, "the motor has no torque left to speed the load up.", "Unload the start or take a larger motor."
        )
    omega = v["speed"] * math.pi / 30.0
    energy = 0.5 * v["inertia"] * omega**2 / 1000.0
    heat = energy * motor / (motor - load)
    out = {
        "start_time": v["inertia"] * omega / (motor - load),
        "kinetic_energy": energy,
        "rotor_heat": heat,
        "stator_heat": v["stator_ratio"] * heat,
    }
    limit = v["allowed_rise"]
    if v["rotor_heat_capacity"] is None:
        if limit is not None or v["cooling_time"] is not None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the number of starts needs rotor_heat_capacity.",
                hint="Give mass times specific heat.",
            )
        return out
    rise = heat / v["rotor_heat_capacity"]
    out["rotor_rise"] = rise
    if limit is None:
        if v["cooling_time"] is not None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: the starts per hour need allowed_rise.", hint="Give the limit."
            )
        return out
    count = math.floor(limit / rise * (1.0 + 1e-12))
    if count > 100000:
        raise scope_error(
            CALC_ID, "a start hardly warms the rotor: this check is not needed.", "Check inertia and heat capacity."
        )
    out["starts_in_a_row"] = count
    if count < 1:
        ctx.warn("too_hot", "One start alone passes the allowed temperature rise.")
    elif v["cooling_time"] is not None and rise < limit * (1.0 - 1e-9):
        pause = -v["cooling_time"] * math.log(1.0 - rise / limit)
        out["time_between_starts"] = pause
        out["starts_per_hour"] = 60.0 / pause
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat of motor starts and starts per hour",
        version="1.0.0",
        summary="Heat that a start leaves in the rotor and stator of an induction motor from the inertia of the drive, the time of the start, the temperature rise, the starts allowed in a row and the starts per hour.",
        keywords=(
            "starts per hour",
            "motor starting heat",
            "rotor heating",
            "inertia",
            "direct on line start",
            "thermal limit",
            "起动次数",
            "电机起动发热",
            "转子温升",
            "转动惯量",
            "直接起动",
            "热容量",
        ),
        inputs=(
            Param(
                "inertia",
                "Inertia of motor and load, referred to the motor shaft.",
                unit="kg*m**2",
                symbol="J",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed after the start.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "motor_torque",
                "Mean torque of the motor during the start.",
                unit="N*m",
                symbol="T_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_torque",
                "Mean torque of the load during the start.",
                unit="N*m",
                symbol="T_l",
                required=False,
                default=0.0,
                default_reason="start without load",
                hard_min=0.0,
            ),
            Param(
                "rotor_heat_capacity",
                "Mass of the rotor cage times its specific heat.",
                unit="kJ/K",
                symbol="C_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_rise",
                "Temperature rise of the cage allowed for starting, on top of the running temperature.",
                unit="delta_degC",
                symbol="Δt_z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=500.0,
            ),
            Param(
                "cooling_time",
                "Time constant with which the cage cools between starts.",
                unit="min",
                symbol="τ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stator_ratio",
                "Heat of the stator winding over that of the rotor during the start.",
                symbol="r_s",
                required=False,
                default=1.0,
                default_reason="like resistances in stator and rotor",
                hard_min=0.0,
                hard_max=5.0,
            ),
        ),
        outputs=(
            Output("start_time", "Time of the start.", "s", "t_s"),
            Output("kinetic_energy", "Kinetic energy at speed.", "kJ", "E_k"),
            Output("rotor_heat", "Heat in the rotor per start.", "kJ", "E_r"),
            Output("stator_heat", "Heat in the stator winding per start.", "kJ", "E_s"),
            Output("rotor_rise", "Temperature rise of the cage per start.", "delta_degC", "Δt_r"),
            Output("starts_in_a_row", "Starts allowed one after the other.", "1", "N"),
            Output("time_between_starts", "Least time between starts for ever.", "min", "t_o"),
            Output("starts_per_hour", "Starts per hour for ever.", "1/hour", "z"),
        ),
        formulas=(
            "t_s = J·ω/(T_m − T_l), E_k = J·ω²/2",
            "E_r = E_k·T_m/(T_m − T_l), E_s = r_s·E_r",
            "Δt_r = E_r/C_r, N = ⌊Δt_z/Δt_r⌋",
            "t_o = −τ·ln(1 − Δt_r/Δt_z), z = 1/t_o",
        ),
        assumptions=(
            "Motor and load torque are mean values over the start.",
            "The heat stays in the cage during the start.",
            "Between starts the cage cools with one time constant.",
        ),
        limitations=(
            "The number of starts the maker allows governs; bars, end rings and the winding ends also suffer from forces.",
            "Deep bars heat unevenly: their top gets hotter than the mean.",
            "Soft starters lengthen the start and do not lower the heat in the rotor; a frequency converter does.",
        ),
        sources=(STARTING_HEAT,),
        related=(
            "mechanical/Q-5106",
            "mechanical/Q-5001",
            "mechanical/M-7303",
        ),
        formula=_formula,
    )
)
