"""mechanical/Q-5106 — starting time of a pump or fan."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import START, scope_error

CALC_ID = "mechanical/Q-5106"


def _formula(v, ctx):
    if v["mean_torque_ratio"] is None and v["ramp_time"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give mean_torque_ratio for a start on the mains or ramp_time for a converter.",
            hint="The mean torque follows from the torque curve of the motor.",
        )
    omega = v["speed"] * math.pi / 30.0
    rated, load = 1000.0 * v["motor_power"] / omega, 1000.0 * v["load_power"] / omega
    square = v["voltage_ratio"] ** 2
    out = {"rated_torque": rated, "load_torque": load, "least_torque_ratio": load / (square * rated)}
    if v["mean_torque_ratio"] is not None:
        motor = v["mean_torque_ratio"] * square * rated
        if motor <= load * (1.0 + 1e-9):
            raise scope_error(
                CALC_ID,
                "the mean torque of the motor does not exceed the torque of the load, so the speed is never reached.",
                "Start against a closed valve, at a higher voltage or with a converter.",
            )
        time = v["inertia"] * omega / math.sqrt(motor * load) * math.atanh(math.sqrt(load / motor))
        out["starting_time"] = time
        if v["allowed_time"] is not None and time > v["allowed_time"]:
            ctx.warn(
                "start_too_long", f"The start takes {time:.3g} s, longer than the {v['allowed_time']:.3g} s allowed."
            )
    if v["ramp_time"] is not None:
        out["ramp_torque"] = load + v["inertia"] * omega / v["ramp_time"]
        out["ramp_torque_ratio"] = out["ramp_torque"] / rated
        if out["ramp_torque_ratio"] > 1.0 + 1e-9:
            ctx.warn("ramp_too_fast", "The ramp needs more than the rated torque; ask for a longer one.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Starting time of a pump or fan",
        version="1.0.0",
        summary="Time that a pump or fan needs to reach its speed with a given mean motor torque and a load that rises with the square of the speed, for a closed or an open valve and at reduced voltage, and the torque for a ramp with a frequency converter.",
        keywords=(
            "pump starting time",
            "acceleration time",
            "reduced voltage start",
            "closed valve start",
            "VFD ramp torque",
            "起动时间",
            "闭阀起动",
            "降压起动",
            "变频起动",
            "加速力矩",
        ),
        inputs=(
            Param("speed", "Speed after the start.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "inertia",
                "Inertia of motor, coupling, rotor and the liquid in it (m·r², not GD²).",
                unit="kg*m**2",
                symbol="J",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "motor_power",
                "Rated output of the motor.",
                unit="kW",
                symbol="P_N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_power",
                "Shaft power at full speed with the valve as it is during the start.",
                unit="kW",
                symbol="P_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mean_torque_ratio",
                "Mean torque of the motor during the start over its rated torque, at full voltage.",
                symbol="m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "voltage_ratio",
                "Voltage at the motor over the rated voltage.",
                symbol="u",
                required=False,
                default=1.0,
                default_reason="direct start at full voltage",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "ramp_time",
                "Time of a linear ramp with a frequency converter.",
                unit="s",
                symbol="t_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_time",
                "Longest starting time that the motor allows.",
                unit="s",
                symbol="t_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("starting_time", "Time to the full speed with the motor torque.", "s", "t_s"),
            Output("rated_torque", "Rated torque of the motor.", "N*m", "M_N"),
            Output("load_torque", "Torque of the load at full speed.", "N*m", "M_L"),
            Output(
                "least_torque_ratio",
                "Mean torque ratio below which the speed is never reached, at this voltage.",
                "1",
                "m_0",
            ),
            Output("ramp_torque", "Largest torque during the ramp, at its end.", "N*m", "M_r"),
            Output("ramp_torque_ratio", "That torque over the rated torque.", "1", "r_r"),
        ),
        formulas=(
            "M_N = P_N/ω, M_L = P_s/ω",
            "J·dω/dt = M_m − M_L·(ω/ω_N)², M_m = m·u²·M_N",
            "t_s = J·ω/√(M_m·M_L)·artanh√(M_L/M_m)",
            "m_0 = M_L/(u²·M_N)",
            "M_r = M_L + J·ω/t_r, r_r = M_r/M_N",
        ),
        assumptions=(
            "The torque of the load follows the square of the speed from the start.",
            "The torque of the motor is replaced by its mean, which falls with the square of the voltage.",
        ),
        limitations=(
            "Static friction of packings and bearings at the first turn is left out.",
            "With an open valve on a long pipe the flow builds up slowly, so the load is smaller at first and the time shorter.",
            "For the full torque curves use mechanical/M-7303.",
        ),
        sources=(START,),
        related=(
            "mechanical/M-7303",
            "mechanical/Q-5101",
            "mechanical/P-338",
        ),
        formula=_formula,
    )
)
