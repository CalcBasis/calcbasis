"""mechanical/M-7307 — force, torque and power to lift a load or to move it up a slope."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._motion import RPM, G, efficiency

CALC_ID = "mechanical/M-7307"

SLOPE = Source(
    title="Forces on a load on a slope",
    license_status="own_derivation",
    note="Weight along the slope, friction square to it and inertia add up when the load goes up. Going down the friction "
    "holds back, and the losses of the drive help to brake. A lift is a slope of 90°.",
)


def _formula(v, ctx):
    slope = math.radians(v["slope_angle"])
    weight = v["mass"] * G
    along, square = weight * math.sin(slope), weight * math.cos(slope)
    balance = v["counterweight"] * G
    if v["slope_angle"] == 90.0:
        square = 0.0
    if v["counterweight"] and v["slope_angle"] != 90.0:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: a counterweight is only taken into account for a lift, with slope_angle = 90°.",
            hint="Leave out counterweight on a slope.",
        )
    rub = v["friction_coefficient"] * square + v["extra_resistance"]
    moved = v["mass"] + v["counterweight"]
    push = moved * v["acceleration"]
    steady = along - balance + rub
    falls, eta = v["rope_falls"], v["efficiency"]
    speed = v["speed"]

    def motor(force: float) -> float:
        """Force at the motor side: losses add when driving and help when braking."""
        return force / eta if force >= 0.0 else force * eta

    down = along - balance - rub
    result = {
        "steady_force": steady,
        "starting_force": steady + push,
        "steady_power": motor(steady) * speed / 1000.0,
        "peak_power": motor(steady + push) * speed / 1000.0,
        "lowering_force": down,
        "lowering_power": motor(-down) * speed / 1000.0,
        "rope_speed": speed * falls,
        "rope_force": steady / falls,
    }
    if v["drum_diameter"] is not None:
        radius = v["drum_diameter"] / 2000.0
        result["drum_torque"] = steady / falls * radius
        result["drum_speed"] = speed * falls / radius / RPM
        result["holding_torque"] = max(down, 0.0) / falls * radius
    if v["slope_angle"] < 90.0 and down > 0.0:
        ctx.warn("runs_back", "Without a brake the load runs back: friction alone does not hold it on this slope.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Drive load for lifting and inclined conveying",
        version="1.0.0",
        summary=(
            "Force, drum torque and motor power to lift a load or to pull it up a slope, while starting and running, and the power "
            "that comes back when it goes down."
        ),
        keywords=(
            "hoist motor power",
            "lifting power",
            "inclined conveyor force",
            "winch torque",
            "load torque",
            "提升功率",
            "起升机构功率",
            "卷筒力矩",
            "斜坡牵引力",
            "输送机驱动力",
        ),
        inputs=(
            positive("mass", "Mass of the load with hook, cage or carriage.", "kg", "m"),
            positive("speed", "Speed of the load.", "m/s", "v"),
            Param(
                "slope_angle",
                "Angle of the slope; 90° for lifting straight up, 0° for a level way.",
                unit="deg",
                symbol="α",
                default=90.0,
                default_reason="lifting",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "friction_coefficient",
                "Friction or rolling resistance on the slope, for wheels from mechanical/M-7308.",
                symbol="μ",
                default=0.0,
                default_reason="no friction",
                hard_min=0.0,
            ),
            Param(
                "extra_resistance",
                "Other constant resistance along the way, such as guides or wind.",
                unit="N",
                symbol="F_x",
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "counterweight",
                "Mass of a counterweight, only for lifting.",
                unit="kg",
                symbol="m_G",
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "acceleration",
                "Acceleration when starting upwards.",
                unit="m/s**2",
                symbol="a",
                default=0.0,
                default_reason="only steady motion",
                hard_min=0.0,
            ),
            efficiency("efficiency", "Efficiency between motor and load, with the rope pulleys.", "η"),
            Param(
                "rope_falls",
                "Number of ropes that carry the load for each rope that runs onto the drum.",
                symbol="k",
                default=1,
                default_reason="load hangs directly on the drum",
                hard_min=1,
                hard_max=50,
                whole=True,
            ),
            positive(
                "drum_diameter", "Diameter of the drum or pulley, to the centre of the rope.", "mm", "D", required=False
            ),
        ),
        outputs=(
            Output("steady_force", "Force at constant speed upwards.", "N", "F"),
            Output("starting_force", "Force while starting upwards.", "N", "F_a"),
            Output("steady_power", "Motor power at constant speed upwards.", "kW", "P"),
            Output("peak_power", "Motor power at the end of the start.", "kW", "P_a"),
            Output("rope_force", "Force of the rope on the drum, without losses.", "N", "F_s"),
            Output("rope_speed", "Speed of the rope on the drum.", "m/s", "v_s"),
            Output("drum_torque", "Drum torque at constant speed upwards.", "N*m", "T"),
            Output("drum_speed", "Speed of the drum.", "rpm", "n"),
            Output("holding_torque", "Drum torque that a brake has to hold at rest, less the friction.", "N*m", "T_H"),
            Output("lowering_force", "Force that pulls the load down against the drive.", "N", "F_d"),
            Output("lowering_power", "Motor power going down; negative when the motor brakes.", "kW", "P_down"),
        ),
        formulas=(
            "F = (m·sin α − m_G)·g + μ·m·g·cos α + F_x, F_a = F + (m + m_G)·a",
            "P = F·v/η, P_a = F_a·v/η",
            "F_d = (m·sin α − m_G)·g − μ·m·g·cos α − F_x",
            "P_down = −F_d·v·η if F_d > 0, else −F_d·v/η",
            "F_s = F/k, v_s = k·v, T = F_s·D/2, n = 60·v_s/(π·D), g = 9.80665 m/s²",
        ),
        assumptions=("Constant friction, a rope without weight, and the same efficiency up and down.",),
        limitations=(
            "The inertia of motor and gears adds to the starting torque; see mechanical/M-7302.",
            "Cranes and lifts have their own rules for loads, ropes and brakes, which are not applied here.",
        ),
        sources=(SLOPE,),
        related=("mechanical/M-7306", "mechanical/M-7308", "mechanical/M-7206"),
        formula=_formula,
    )
)
