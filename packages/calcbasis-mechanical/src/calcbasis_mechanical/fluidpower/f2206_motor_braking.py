"""mechanical/F-2206 — stopping a rotating load with a hydraulic motor and its relief valve."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import DISPLACEMENT_HINT, efficiency, pressure
from ._oil import positive

CALC_ID = "mechanical/F-2206"

BRAKING = Source(
    title="CalcBasis derivation from Newton's law for rotation and the energy balance of the motor",
    license_status="own_derivation",
    note="A motor that is driven by its load works as a pump: its friction then helps to brake.",
)


def _formula(v, ctx):
    omega = 2.0 * math.pi * v["motor_speed"] / 60.0
    motor = v["displacement"] * v["brake_pressure"] / (20.0 * math.pi) / v["motor_mechanical_efficiency"]
    total = motor + v["friction_torque"] - v["driving_torque"]
    if total <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the load drives with {v['driving_torque']:.4g} N·m, more than motor and friction hold. The "
            "load would not stop. No result is returned.",
            hint="Raise the pressure of the brake valve, take a larger motor, or add a mechanical brake.",
        )
    decel = total / v["inertia"]
    time = omega / decel
    turns = v["motor_speed"] * time / 120.0
    return {
        "stopping_time": time,
        "motor_turns": turns,
        "load_angle": 360.0 * turns / v["gear_ratio"],
        "motor_brake_torque": motor,
        "braking_torque": total,
        "deceleration": decel,
        "kinetic_energy": v["inertia"] * omega**2 / 2000.0,
        "oil_heat": v["displacement"] * turns * v["brake_pressure"] / 1e4,
        "peak_heat_power": v["displacement"] * v["motor_speed"] * v["brake_pressure"] / 6e5,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Braking a hydraulic motor: stopping time, angle and heat",
        version="1.0.0",
        summary=(
            "Time and angle in which a hydraulic motor stops its load when the valve closes and the oil has to leave "
            "over a brake or crossover relief valve, with the braking torque and the heat that goes into the oil."
        ),
        keywords=(
            "motor braking",
            "crossover relief valve",
            "brake valve",
            "stopping time",
            "stopping angle",
            "deceleration torque",
            "swing stop",
            "马达制动",
            "制动时间",
            "制动角",
            "缓冲溢流阀",
            "回转制动",
            "制动压力",
        ),
        inputs=(
            positive("inertia", "Moment of inertia of all turning parts, referred to the motor.", "kg*m**2", "J"),
            positive("motor_speed", "Speed of the motor when the braking starts.", "rpm", "n"),
            positive(
                "displacement",
                f"Displacement of the motor per revolution. {DISPLACEMENT_HINT}",
                "cm**3/rev",
                "V_g",
            ),
            pressure("brake_pressure", "Setting of the brake valve less the pressure on the filling side.", "Δp"),
            efficiency(
                "motor_mechanical_efficiency",
                "Hydraulic-mechanical efficiency of the motor.",
                "η_hm",
                required=False,
                default=1.0,
                default_reason="friction of the motor left out, which gives the longer stop",
            ),
            Param(
                "friction_torque",
                "Friction of the load, referred to the motor.",
                unit="N*m",
                symbol="T_f",
                required=False,
                default=0.0,
                default_reason="friction left out",
                hard_min=0.0,
            ),
            Param(
                "driving_torque",
                "Torque with which the load keeps driving, such as wind or a slope, referred to the motor.",
                unit="N*m",
                symbol="T_d",
                required=False,
                default=0.0,
                default_reason="the load does not drive",
                hard_min=0.0,
            ),
            Param(
                "gear_ratio",
                "Motor speed over load speed, for the angle of the load.",
                symbol="i",
                required=False,
                default=1.0,
                default_reason="motor directly on the load",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("stopping_time", "Time to standstill.", "s", "t_b"),
            Output("load_angle", "Angle the load turns until it stands.", "deg", "φ_L"),
            Output("motor_turns", "Turns of the motor until it stands.", "1", "z"),
            Output("motor_brake_torque", "Braking torque of the motor.", "N*m", "T_M"),
            Output("braking_torque", "Torque that slows the load down.", "N*m", "T_b"),
            Output("kinetic_energy", "Energy of the turning parts at the start.", "kJ", "E_k"),
            Output("oil_heat", "Heat that goes into the oil at the brake valve.", "kJ", "W"),
            Output("peak_heat_power", "Heat flow at the start of the braking.", "kW", "P_h"),
            Output("deceleration", "Angular deceleration of the motor.", "rad/s**2", "α", intermediate=True),
        ),
        formulas=(
            "T_M = V_g·Δp/(2·π·η_hm)",
            "T_b = T_M + T_f − T_d",
            "α = T_b/J, t_b = 2·π·n/α",
            "z = n·t_b/2, φ_L = 360°·z/i",
            "E_k = J·(2·π·n)²/2",
            "W = V_g·Δp·z, P_h = V_g·n·Δp",
        ),
        assumptions=(
            "The brake valve holds its pressure constant until the load stands.",
            "The motor is kept full of oil on its suction side.",
        ),
        limitations=(
            "Leakage lets the load creep on after the stop; a holding brake is needed for standstill.",
            "The springiness of the oil makes the load swing back and forth, see mechanical/F-8303.",
        ),
        sources=(BRAKING,),
        related=("mechanical/F-8002", "mechanical/F-8203", "mechanical/F-2202", "mechanical/F-4108"),
        formula=_formula,
    )
)
