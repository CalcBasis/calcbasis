"""mechanical/M-7302 — inertia of a load as seen by the motor."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._motion import RPM, efficiency

CALC_ID = "mechanical/M-7302"

ENERGY = Source(
    title="Inertia and torque referred to the motor shaft",
    license_status="own_derivation",
    note="The referred inertia stores the same kinetic energy at the speed of the motor. A force does the same work per turn "
    "as its torque at the motor, apart from the losses.",
)


def _formula(v, ctx):
    ratio, travel = v["gear_ratio"], v["travel_per_turn"]
    if travel is None and (v["moving_mass"] or v["load_force"] or v["acceleration"] is not None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a mass, force or acceleration in a straight line needs travel_per_turn.",
            hint="Give the lead of the screw, or π times the diameter of the pinion, pulley or wheel.",
        )
    arm = 0.0 if travel is None else travel / 2000.0 / math.pi
    straight = v["moving_mass"] * arm**2
    slow = v["output_inertia"] + straight
    referred = slow / ratio**2
    own = v["motor_inertia"] + v["input_inertia"]
    total = referred + own
    torque = (v["load_force"] * arm + v["load_torque"]) / ratio / v["efficiency"]
    result = {
        "referred_inertia": referred,
        "total_inertia": total,
        "mass_inertia": straight,
        "static_torque": torque,
    }
    if v["motor_inertia"] > 0.0:
        result["inertia_ratio"] = (referred + v["input_inertia"]) / v["motor_inertia"]
        if result["inertia_ratio"] > 10.0:
            ctx.warn(
                "inertia_ratio",
                f"The load has {result['inertia_ratio']:.3g} times the inertia of the motor. A servo drive with a soft coupling "
                "or belt then gets hard to control; many makers advise less than 5 to 10.",
            )
    if own > 0.0 and slow > 0.0:
        result["best_ratio"] = math.sqrt(slow / own)
    speedup = None
    if v["acceleration"] is not None:
        speedup = v["acceleration"] / arm * ratio
    elif v["angular_acceleration"] is not None:
        speedup = v["angular_acceleration"] * ratio
    if v["acceleration"] is not None and v["angular_acceleration"] is not None:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: acceleration and angular_acceleration are both given.",
            hint="Give the one you know; the other follows from travel_per_turn.",
        )
    if speedup is not None:
        push = (referred / v["efficiency"] + own) * speedup
        result["acceleration_torque"] = push
        result["motor_torque"] = push + torque
    if v["load_speed"] is not None:
        if travel is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: load_speed needs travel_per_turn.",
                hint="Give the travel of the load in one turn of the output shaft.",
            )
        result["motor_speed"] = v["load_speed"] / arm * ratio / RPM
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Load inertia referred to the motor",
        version="1.0.0",
        summary=(
            "Inertia and torque of a load behind a gear, screw, belt or rack as the motor feels them, the inertia ratio and the "
            "gear ratio for the fastest start."
        ),
        keywords=(
            "reflected inertia",
            "inertia ratio",
            "ball screw inertia",
            "rack and pinion inertia",
            "motor inertia matching",
            "负载惯量折算",
            "惯量比",
            "惯量匹配",
            "丝杠惯量",
            "折算到电机轴",
        ),
        inputs=(
            Param(
                "moving_mass",
                "Mass that moves in a line.",
                unit="kg",
                symbol="m",
                default=0.0,
                default_reason="only turning parts",
                hard_min=0.0,
            ),
            positive(
                "travel_per_turn",
                "Travel of the load in one turn of the output shaft: the lead of a screw, or π·D of a pinion, pulley or wheel.",
                "mm",
                "u",
                required=False,
            ),
            Param(
                "output_inertia",
                "Inertia of the parts on the output shaft, such as screw, pulleys or turntable.",
                unit="kg*m**2",
                symbol="J_2",
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            positive(
                "gear_ratio",
                "Turns of the motor per turn of the output shaft.",
                None,
                "i",
                required=False,
                default=1.0,
                default_reason="direct drive",
            ),
            Param(
                "input_inertia",
                "Inertia of coupling and gearbox on the motor shaft.",
                unit="kg*m**2",
                symbol="J_1",
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "motor_inertia",
                "Inertia of the motor.",
                unit="kg*m**2",
                symbol="J_M",
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "load_force",
                "Force against the motion of the mass.",
                unit="N",
                symbol="F",
                default=0.0,
                default_reason="no force",
                hard_min=0.0,
            ),
            Param(
                "load_torque",
                "Torque against the motion at the output shaft.",
                unit="N*m",
                symbol="T_2",
                default=0.0,
                default_reason="no torque",
                hard_min=0.0,
            ),
            efficiency("efficiency", "Efficiency between motor and load.", "η"),
            positive("acceleration", "Acceleration of the mass.", "m/s**2", "a", required=False),
            positive(
                "angular_acceleration", "Angular acceleration of the output shaft.", "rad/s**2", "α_2", required=False
            ),
            positive("load_speed", "Speed of the mass.", "m/s", "v", required=False),
        ),
        outputs=(
            Output("referred_inertia", "Inertia of the load at the motor shaft.", "kg*m**2", "J_L"),
            Output("total_inertia", "Inertia of everything at the motor shaft.", "kg*m**2", "J"),
            Output("inertia_ratio", "Inertia of the load over that of the motor.", "1", "k_J"),
            Output("best_ratio", "Gear ratio that accelerates a load without friction fastest.", "1", "i_opt"),
            Output("mass_inertia", "Inertia of the moving mass at the output shaft.", "kg*m**2", "J_m"),
            Output("static_torque", "Motor torque at constant speed.", "N*m", "T_L"),
            Output("acceleration_torque", "Motor torque for the acceleration alone.", "N*m", "T_a"),
            Output("motor_torque", "Motor torque while accelerating.", "N*m", "T"),
            Output("motor_speed", "Speed of the motor.", "rpm", "n"),
        ),
        formulas=(
            "J_m = m·(u/(2·π))², J_L = (J_2 + J_m)/i²",
            "J = J_L + J_1 + J_M, k_J = (J_L + J_1)/J_M",
            "i_opt = √((J_2 + J_m)/(J_1 + J_M))",
            "T_L = (F·u/(2·π) + T_2)/(i·η)",
            "α_2 = 2·π·a/u, T_a = (J_L/η + J_1 + J_M)·i·α_2, T = T_a + T_L",
            "n = 60·i·v/u",
        ),
        assumptions=("Stiff drive without play, and losses that grow with the torque that passes through.",),
        limitations=(
            "When the load is braked, the losses help, so less motor torque is needed than calculated here.",
            "For several shafts in a gearbox refer their inertias first with mechanical/M-2111.",
        ),
        sources=(ENERGY,),
        related=("mechanical/M-7301", "mechanical/M-7303", "mechanical/M-7305"),
        formula=_formula,
    )
)
