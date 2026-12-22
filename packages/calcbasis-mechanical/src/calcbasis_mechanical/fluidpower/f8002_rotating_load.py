"""mechanical/F-8002 — torque to start and turn a rotating load with a hydraulic motor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import DISPLACEMENT_HINT, efficiency
from ._oil import positive

CALC_ID = "mechanical/F-8002"

ROTATION = Source(
    title="CalcBasis derivation from Newton's law for rotation and the energy balance of a gearbox and a motor",
    license_status="own_derivation",
    note="T = J·α; no empirical coefficient is involved.",
)
ORIENTAL = Source(
    title="Motor sizing calculations",
    publisher="Oriental Motor",
    license_status="method_cited",
    url="https://orientalmotor.com/technology/motor-sizing-calculations.html",
    note="Read for the method only: load torque and acceleration torque are added. The equations on the page are "
    "pictures and were not read.",
)


def _torque(name: str, description: str, symbol: str, reason: str) -> Param:
    return Param(
        name,
        description,
        unit="N*m",
        symbol=symbol,
        required=False,
        default=0.0,
        default_reason=reason,
        hard_min=0.0,
    )


def _formula(v, ctx):
    omega = 2.0 * math.pi * v["load_speed"] / 60.0
    alpha = omega / v["acceleration_time"]
    accelerate = v["inertia"] * alpha
    steady = v["load_torque"] + v["friction_torque"]
    start = accelerate + steady
    gear = v["gear_ratio"] * v["gear_efficiency"]
    out = {
        "starting_torque": start,
        "running_torque": steady,
        "acceleration_torque": accelerate,
        "motor_starting_torque": start / gear,
        "motor_speed": v["load_speed"] * v["gear_ratio"],
        "peak_power": start * omega / v["gear_efficiency"] / 1000.0,
        "kinetic_energy": v["inertia"] * omega**2 / 2000.0,
        "angular_acceleration": alpha,
        "turns": v["load_speed"] * v["acceleration_time"] / 120.0,
    }
    if v["displacement"] is not None:
        per_torque = 20.0 * math.pi / (v["displacement"] * v["motor_mechanical_efficiency"] * gear)
        out["starting_pressure"] = start * per_torque
        out["running_pressure"] = steady * per_torque
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rotating load on a hydraulic motor: starting torque, pressure and power",
        version="1.0.0",
        summary=(
            "Torque to bring a turntable, drum, mixer or fan up to speed in a given time and to keep it turning, "
            "carried through a gearbox to the hydraulic motor, with the pressure difference, the peak power and the "
            "energy that has to be braked again."
        ),
        keywords=(
            "rotating load",
            "acceleration torque",
            "moment of inertia",
            "slewing drive",
            "turntable drive",
            "hydraulic motor starting torque",
            "spin-up time",
            "旋转负载",
            "加速扭矩",
            "转动惯量",
            "回转驱动",
            "起动扭矩",
            "液压马达加速",
        ),
        inputs=(
            positive(
                "inertia",
                "Moment of inertia of everything that turns with the load, about its axis.",
                "kg*m**2",
                "J",
            ),
            positive("load_speed", "Speed of the load after the start.", "rpm", "n_L"),
            positive("acceleration_time", "Time to reach that speed.", "s", "t_a"),
            _torque("load_torque", "Steady torque the work asks for at the load.", "T_L", "no torque from the work"),
            _torque("friction_torque", "Torque of bearings and seals at the load.", "T_f", "friction left out"),
            Param(
                "gear_ratio",
                "Motor speed over load speed.",
                symbol="i",
                required=False,
                default=1.0,
                default_reason="motor directly on the load",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            efficiency(
                "gear_efficiency",
                "Efficiency of the gearbox.",
                "η_G",
                required=False,
                default=1.0,
                default_reason="no gearbox",
            ),
            positive(
                "displacement",
                f"Displacement of the motor per revolution. {DISPLACEMENT_HINT}",
                "cm**3/rev",
                "V_g",
                required=False,
            ),
            efficiency(
                "motor_mechanical_efficiency",
                "Hydraulic-mechanical efficiency of the motor. It is lower at the start than when running.",
                "η_hm",
                required=False,
                default=1.0,
                default_reason="loss of the motor left out; take the value of the catalogue",
            ),
        ),
        outputs=(
            Output("starting_torque", "Torque at the load while it speeds up.", "N*m", "T_s"),
            Output("running_torque", "Torque at the load at steady speed.", "N*m", "T_r"),
            Output("motor_starting_torque", "Torque of the motor while it speeds up the load.", "N*m", "T_M"),
            Output("motor_speed", "Speed of the motor after the start.", "rpm", "n_M"),
            Output("starting_pressure", "Pressure difference over the motor during the start.", "bar", "Δp_s"),
            Output("running_pressure", "Pressure difference over the motor at steady speed.", "bar", "Δp_r"),
            Output("peak_power", "Motor power at the end of the start.", "kW", "P_max"),
            Output("kinetic_energy", "Energy stored in the load at full speed.", "kJ", "E_k"),
            Output("turns", "Turns of the load during the start.", "1", "z"),
            Output("acceleration_torque", "Share of the torque for the acceleration.", "N*m", "T_a", intermediate=True),
            Output("angular_acceleration", "Angular acceleration.", "rad/s**2", "α", intermediate=True),
        ),
        formulas=(
            "ω = 2·π·n_L, α = ω/t_a",
            "T_a = J·α",
            "T_r = T_L + T_f, T_s = T_a + T_r",
            "T_M = T_s/(i·η_G), n_M = i·n_L",
            "Δp = 2·π·T/(V_g·η_hm·i·η_G)",
            "P_max = T_s·ω/η_G",
            "E_k = J·ω²/2, z = n_L·t_a/2",
        ),
        assumptions=(
            "The speed rises evenly from standstill.",
            "The inertia of the motor and the gearbox is left out.",
        ),
        limitations=(
            "A motor with a small oil volume can start with a jerk; the pressure peak is then higher.",
            "To stop the load, the kinetic energy has to go over a brake valve or a brake.",
        ),
        sources=(ROTATION, ORIENTAL),
        related=("mechanical/F-2204", "mechanical/F-2202", "mechanical/F-8303", "mechanical/F-2211"),
        formula=_formula,
    )
)
