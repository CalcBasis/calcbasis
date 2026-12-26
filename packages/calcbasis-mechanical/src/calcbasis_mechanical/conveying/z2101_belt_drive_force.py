"""mechanical/Z-2101 — resistance and drive force of a belt conveyor (method of ISO 5048)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import POWER, G, belt_code, interpolate

CALC_ID = "mechanical/Z-2101"


# secondary factor over the length in m, read from the curve in the code
FACTOR = (
    (80.0, 1.90),
    (100.0, 1.78),
    (150.0, 1.58),
    (200.0, 1.46),
    (300.0, 1.32),
    (400.0, 1.24),
    (500.0, 1.19),
    (600.0, 1.16),
    (700.0, 1.13),
    (800.0, 1.11),
    (900.0, 1.10),
    (1000.0, 1.09),
    (1500.0, 1.06),
    (2000.0, 1.05),
    (2500.0, 1.04),
    (5000.0, 1.03),
)


def _formula(v, ctx):
    length, lift, speed = v["length"], v["lift"], v["speed"]
    if abs(lift) >= length:
        raise CalcError("invalid_value", f"{CALC_ID}: the lift must be less than the length.", hint="Check both.")
    slope = math.asin(lift / length)
    factor, given = v["secondary_factor"], v["secondary_resistance"]
    if factor is not None and given is not None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give secondary_factor or secondary_resistance, not both.",
            hint="Each replaces the other.",
        )
    if factor is None and given is None:
        if length < 80.0:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: below 80 m the code gives no safe secondary factor.",
                hint="Give secondary_resistance from mechanical/Z-2104 and mechanical/Z-2106, or secondary_factor.",
            )
        factor = interpolate([(math.log(x), y) for x, y in FACTOR], math.log(length))
        ctx.default_used("secondary_factor", round(factor, 4), "1", "curve of the code for this length")
    load = v["flow"] / 3.6 / speed
    tilt = math.cos(slope) if abs(slope) >= math.radians(18.0) else 1.0

    def forces(material):
        moving = v["carrying_idler_mass"] + v["return_idler_mass"] + (2.0 * v["belt_mass"] + material) * tilt
        main = v["friction"] * length * G * moving / 1000.0
        secondary = given if given is not None else (factor - 1.0) * main
        rise = material * lift * G / 1000.0
        return main, secondary, rise, main + secondary + rise + v["special_resistance"]

    main, secondary, rise, force = forces(load)
    empty = forces(0.0)[3]
    if force < 0.0:
        ctx.warn("regenerative", "The load drives the belt: the motor must brake and the conveyor needs a brake.")
    if lift < 0.0 and v["friction"] > 0.012:
        ctx.warn(
            "downhill_friction",
            "Downhill a high friction is not on the safe side. The code uses 0.012 for conveyors that brake: "
            "calculate that case as well.",
        )
    return {
        "drive_force": force,
        "empty_force": empty,
        "main_resistance": main,
        "secondary_part": secondary,
        "slope_resistance": rise,
        "factor_used": (main + secondary) / main,
        "pulley_power": force * speed,
        "empty_power": empty * speed,
        "line_load": load,
        "slope_angle": math.degrees(slope),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Resistance and drive force of a belt conveyor (method of ISO 5048)",
        version="1.0.0",
        summary="Force at the drive pulley of a belt conveyor from the main, secondary, slope and special resistances, loaded and empty, with the power at the pulley.",
        keywords=(
            "belt conveyor drive force",
            "effective tension",
            "main resistance",
            "artificial friction coefficient",
            "secondary resistance factor",
            "ISO 5048",
            "IS 11592",
            "downhill conveyor",
            "带式输送机阻力",
            "圆周力",
            "模拟摩擦系数",
            "附加阻力系数",
            "驱动功率",
        ),
        inputs=(
            Param("flow", "Mass flow.", unit="t/h", symbol="Q", hard_min=0.0),
            Param(
                "speed", "Speed of the belt or chain.", unit="m/s", symbol="V", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "length",
                "Length of the conveyor between the pulley centres, along the belt.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lift",
                "Height that the material is raised, negative downhill.",
                unit="m",
                symbol="H",
                required=False,
                default=0.0,
                default_reason="level conveyor",
            ),
            Param(
                "belt_mass",
                "Mass of the belt per metre.",
                unit="kg/m",
                symbol="m_B",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "carrying_idler_mass",
                "Turning mass of the carrying rollers per metre of conveyor: mass of one set over its spacing.",
                unit="kg/m",
                symbol="m_c",
                hard_min=0.0,
            ),
            Param("return_idler_mass", "The same for the return rollers.", unit="kg/m", symbol="m_r", hard_min=0.0),
            Param(
                "friction",
                "Artificial friction coefficient: 0.016 for well aligned belts with easy rollers, 0.020 usual, up to 0.030 for poor alignment, dust, cold or stiff material, 0.012 for downhill conveyors that brake.",
                symbol="f",
                required=False,
                default=0.02,
                default_reason="basic value of the code for well aligned conveyors",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.2,
            ),
            Param(
                "secondary_factor",
                "Main and secondary resistance over the main resistance. Without it the value is read from the curve of the code for the length; below 80 m it must be given, or the secondary resistance itself.",
                symbol="α",
                required=False,
                hard_min=1.0,
            ),
            Param(
                "secondary_resistance",
                "Secondary resistance at the loading point and the pulleys, instead of the factor.",
                unit="kN",
                symbol="R_s",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "special_resistance",
                "Special resistances: tilted idlers, skirts, cleaners and ploughs.",
                unit="kN",
                symbol="R_sp",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output(
                "drive_force",
                "Force of the drive on the belt when loaded; negative if the belt drives the motor.",
                "kN",
                "T_E",
            ),
            Output("empty_force", "The same with an empty belt.", "kN", "T_E0"),
            Output("main_resistance", "Main resistance, loaded.", "kN", "R"),
            Output("secondary_part", "Secondary resistance.", "kN", "R_s2"),
            Output("slope_resistance", "Force that lifts the material.", "kN", "R_SL"),
            Output("factor_used", "Factor of the secondary resistance.", "1", "α_u"),
            Output("pulley_power", "Power at the pulley, loaded.", "kW", "P_DP"),
            Output("empty_power", "Power at the pulley, empty.", "kW", "P_0"),
            Output("line_load", "Material per metre.", "kg/m", "m_G"),
            Output("slope_angle", "Slope of the conveyor.", "deg", "δ"),
        ),
        formulas=(
            "m_G = Q/(3.6·V), δ = asin(H/L)",
            "R = f·L·g·[m_c + m_r + (2·m_B + m_G)·cos δ], cos δ = 1 below 18°",
            "R_SL = m_G·H·g",
            "T_E = α·R + R_SL + R_sp, or R + R_s + R_SL + R_sp",
            "P_DP = T_E·V",
        ),
        assumptions=(
            "The belt is evenly loaded over its whole length and has one slope.",
            "With a given secondary or special resistance the same value is used for the empty belt.",
        ),
        limitations=(
            "The curve for the secondary factor was read from a printed figure, to about 0.02.",
            "For a belt with several slopes the partly loaded cases can be worse than the full one; calculate each section.",
            "The friction coefficient holds for a filling of 70 to 110 %, trough angles of about 30 deg, speeds of about 5 m/s and 20 °C.",
        ),
        sources=(
            belt_code(
                "Clause 8.5.1, equations 4 to 10, figure 6",
                "Read for the resistances, the friction values and the curve of the secondary factor.",
            ),
            POWER,
        ),
        related=(
            "mechanical/Z-2104",
            "mechanical/Z-2106",
            "mechanical/Z-2108",
            "mechanical/Z-2201",
            "mechanical/Z-3001",
            "mechanical/Z-2006",
        ),
        formula=_formula,
    )
)
