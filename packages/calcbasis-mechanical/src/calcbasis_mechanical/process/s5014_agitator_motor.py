"""mechanical/S-5014 — motor power and shaft of an agitator."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import AGITATOR_CODE, MECHANICS, positive

CALC_ID = "mechanical/S-5014"

STALL = {"light": 1.5, "heavy": 2.5}


def _formula(v, ctx):
    power, speed = v["impeller_power"], v["speed"] / 60.0
    gland = v["gland_loss"]
    if gland is None:
        gland = max(0.1 * power, 0.3)
    if v["drive"] == "gearbox":
        needed = (power + gland) / 0.8
    else:
        needed = 1.05 * power + gland
    least = needed * v["start_margin"]
    motor = least if v["motor_power"] is None else v["motor_power"]
    if motor < needed * (1.0 - 1e-9):
        ctx.warn("motor_too_small", "The motor is weaker than normal operation needs.")
    elif motor < least * (1.0 - 1e-9):
        ctx.warn("no_reserve", "The motor carries normal operation but not the reserve for starting.")
    rated = motor * 1000.0 / (2.0 * math.pi * speed)
    out = {
        "least_motor_power": least,
        "running_power": needed,
        "gland_power": gland,
        "drive_power": needed - power - gland,
        "impeller_torque": power * 1000.0 / (2.0 * math.pi * speed),
        "rated_torque": rated,
        "start_torque": 2.5 * rated,
        "stall_torque": STALL[v["duty"]] * rated,
    }
    stress, limit = v["allowable_shear"], v["yield_strength"]
    sizes = []
    if stress is not None:
        out["start_diameter"] = 1000.0 * (16.0 * out["start_torque"] / (math.pi * stress * 1e6)) ** (1.0 / 3.0)
        sizes.append(out["start_diameter"])
    if limit is not None:
        if v["impeller_diameter"] is None or v["overhang"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: impeller_diameter and overhang are needed for the stalled impeller.",
                hint="Give the diameter of the impeller and its distance below the last bearing.",
            )
        force = out["stall_torque"] / (0.75 * v["impeller_diameter"] / 2000.0)
        moment = force * v["overhang"] / 1000.0
        out["stall_force"] = force
        out["stall_moment"] = moment
        equal = math.hypot(moment, out["stall_torque"])
        out["stall_diameter"] = 1000.0 * (32.0 * equal / (math.pi * limit * 1e6)) ** (1.0 / 3.0)
        sizes.append(out["stall_diameter"])
    if sizes:
        out["shaft_diameter"] = max(sizes)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Motor power and shaft diameter of an agitator",
        version="1.0.0",
        summary=(
            "Motor power for an agitator with the losses of gland and gearbox and a reserve for starting, the "
            "torque that follows, and the shaft that carries the start and a jammed impeller, after IS 9522."
        ),
        keywords=(
            "agitator motor power",
            "mixer motor sizing",
            "gland loss",
            "agitator shaft diameter",
            "jammed impeller",
            "stalled torque",
            "IS 9522",
            "搅拌电机功率",
            "搅拌轴直径",
            "搅拌轴扭矩",
            "填料函损失",
            "减速机损失",
            "卡死扭矩",
        ),
        inputs=(
            positive(
                "impeller_power",
                "Power that the impeller gives to the liquid, for example from mechanical/S-5001.",
                "kW",
                "P",
            ),
            positive("speed", "Speed of the impeller.", "rpm", "N"),
            Param(
                "drive",
                "gearbox: gearbox and V-belt take 20 per cent of the input. direct: no gearbox, 5 per cent of the impeller power.",
                kind="choice",
                choices=("gearbox", "direct"),
                required=False,
                default="gearbox",
                default_reason="usual for agitators",
            ),
            Param(
                "gland_loss",
                "Loss of the shaft seal, if it is known. Otherwise 10 per cent of the impeller power, at least 0.3 kW.",
                unit="kW",
                symbol="P_k",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "start_margin",
                "Factor for starting and peak loads, 1 or more. The code asks for a reserve but gives no number.",
                unit="1",
                symbol="f_s",
                hard_min=1.0,
                required=False,
                default=1.0,
                default_reason="no reserve beyond the losses",
            ),
            positive(
                "motor_power",
                "Rated power of the motor that you take. Otherwise the least power is used.",
                "kW",
                "P_g",
                required=False,
            ),
            Param(
                "duty",
                "light: slow impeller clear of wall and baffles, no solids, little power. heavy: everything else.",
                kind="choice",
                choices=("light", "heavy"),
                required=False,
                default="heavy",
                default_reason="the safe choice",
            ),
            positive("allowable_shear", "Safe shear stress of the shaft, for the start.", "MPa", "τ_s", required=False),
            positive(
                "yield_strength", "Yield strength of the shaft, for the jammed impeller.", "MPa", "R_e", required=False
            ),
            positive(
                "impeller_diameter", "Diameter of the impeller, for the jammed impeller.", "mm", "D", required=False
            ),
            positive("overhang", "Distance from the last bearing to the impeller.", "mm", "l", required=False),
        ),
        outputs=(
            Output("least_motor_power", "Least rated power of the motor.", "kW", "P_m"),
            Output("running_power", "Power that the motor gives in normal operation.", "kW", "P_n"),
            Output("gland_power", "Loss in the seal.", "kW", "P_v"),
            Output("drive_power", "Loss in the drive.", "kW", "P_d"),
            Output("impeller_torque", "Torque of the liquid on the impeller.", "N*m", "T"),
            Output("rated_torque", "Rated power of the motor as torque at the speed of the shaft.", "N*m", "T_m"),
            Output("start_torque", "Torque at the start.", "N*m", "T_s"),
            Output("stall_torque", "Torque with a jammed impeller.", "N*m", "T_b"),
            Output("stall_force", "Force on the jammed blade.", "N", "F_b"),
            Output("stall_moment", "Bending moment at the last bearing.", "N*m", "M_b"),
            Output("start_diameter", "Shaft for the start.", "mm", "d_s"),
            Output("stall_diameter", "Shaft for the jammed impeller.", "mm", "d_b"),
            Output("shaft_diameter", "Larger of the two.", "mm", "d"),
        ),
        formulas=(
            "P_v = P_k or max(0.1·P, 0.3 kW)",
            "P_n = (P + P_v)/0.8 (gearbox), 1.05·P + P_v (direct)",
            "P_d = P_n − P − P_v, P_m = f_s·P_n",
            "T = P/(2·π·N), T_m = P_g/(2·π·N), P_g = P_m if not given",
            "T_s = 2.5·T_m, T_b = 1.5·T_m (light), 2.5·T_m (heavy)",
            "d_s = [16·T_s/(π·τ_s)]^(1/3)",
            "F_b = T_b/(0.75·D/2), M_b = F_b·l",
            "d_b = [32·√(M_b² + T_b²)/(π·R_e)]^(1/3), d = max(d_s, d_b)",
        ),
        assumptions=(
            (
                "The jammed impeller is held at one blade, at 75 per cent of its length from the shaft, so that "
                "the shaft bends and twists."
            ),
            ("Bending and torsion are combined with the greatest shear stress (Tresca), which is on the safe side."),
            (
                "The rated torque is taken at the speed of the shaft without the loss of the gearbox, also on the "
                "safe side."
            ),
        ),
        limitations=(
            (
                "The critical speed and the deflection at the seal often ask for a thicker shaft: check them, for "
                "example with mechanical/M-2104."
            ),
            ("The standard is a guide of 1980. The maker of the drive knows his losses better."),
            ("Round the motor and the shaft up to the next standard size."),
        ),
        sources=(
            AGITATOR_CODE,
            MECHANICS,
        ),
        related=(
            "mechanical/S-5001",
            "mechanical/S-5013",
            "mechanical/M-2104",
        ),
        formula=_formula,
    )
)
