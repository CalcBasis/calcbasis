"""mechanical/M-7308 — rolling and travel resistance of a vehicle or trolley on wheels."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._drive import positive
from ._motion import RPM, G, efficiency

CALC_ID = "mechanical/M-7308"

WHEEL = Source(
    title="Moments on a loaded wheel",
    license_status="own_derivation",
    note="The contact force acts ahead of the wheel centre by the lever arm f, and the bearing rubs at its own radius. Both "
    "moments together over the wheel radius give the force at the axle. The motor overcomes the moments of the driven wheels "
    "directly, so only the rest goes through the contact.",
)


def _formula(v, ctx):
    wheel, weight = v["wheel_diameter"], v["mass"] * G
    slope = math.atan(v["gradient"])
    down = weight * math.cos(slope)
    roll = 2.0 * v["rolling_arm"] / wheel
    rub = v["bearing_friction"] * v["bearing_diameter"] / wheel
    whole = v["flange_factor"] * (roll + rub)
    rolling = whole * down
    climb = weight * math.sin(slope)
    total = rolling + climb + v["wind_force"]
    result = {
        "travel_resistance": total,
        "rolling_resistance": rolling,
        "grade_resistance": climb,
        "resistance_coefficient": whole,
        "wheel_torque": total * wheel / 2000.0,
        "starting_force": total + v["mass"] * v["mass_factor"] * v["acceleration"],
    }
    if v["speed"] is not None:
        result["travel_power"] = total * v["speed"] / v["efficiency"] / 1000.0
        result["starting_power"] = result["starting_force"] * v["speed"] / v["efficiency"] / 1000.0
        result["wheel_speed"] = 2000.0 * v["speed"] / wheel / RPM
    if v["adhesion_coefficient"] is not None:
        # the motor overcomes the resistance of the driven wheels inside the wheel, so the rail does not have to pass it on
        grip = v["adhesion_coefficient"] * v["driven_share"] * down
        needed = result["starting_force"] - v["driven_share"] * rolling
        result["adhesion_limit"] = grip
        result["adhesion_utilization"] = 100.0 * needed / grip
        result["largest_acceleration"] = max(grip + v["driven_share"] * rolling - total, 0.0) / (
            v["mass"] * v["mass_factor"]
        )
        if needed > grip * (1.0 + 1e-9):
            ctx.warn(
                "wheels_spin", f"The driven wheels have to pass on {needed:.4g} N but grip only up to {grip:.4g} N."
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Rolling and travel resistance on wheels",
        version="1.0.0",
        summary=(
            "Resistance of a trolley, crane or vehicle from rolling, wheel bearings, slope and wind, the power to move it, and "
            "whether the driven wheels grip."
        ),
        keywords=(
            "rolling resistance",
            "travel resistance",
            "crane travel drive",
            "trolley drive power",
            "wheel slip",
            "滚动阻力",
            "运行阻力",
            "小车运行功率",
            "行走机构",
            "车轮打滑",
        ),
        inputs=(
            positive("mass", "Mass of vehicle and load.", "kg", "m"),
            positive("wheel_diameter", "Diameter of the wheels.", "mm", "D"),
            positive(
                "rolling_arm",
                "Lever arm of the rolling resistance, a length that depends on wheel and rail or floor. Take it from tests or "
                "from the rules for the machine.",
                "mm",
                "f",
            ),
            Param(
                "bearing_diameter",
                "Diameter at which the wheel bearings rub.",
                unit="mm",
                symbol="d",
                default=0.0,
                default_reason="bearing friction not counted",
                hard_min=0.0,
            ),
            Param(
                "bearing_friction",
                "Friction coefficient of the wheel bearings.",
                symbol="μ_b",
                default=0.0,
                default_reason="bearing friction not counted",
                hard_min=0.0,
            ),
            positive(
                "flange_factor",
                "Factor for flanges and hubs that rub sideways.",
                None,
                "c",
                required=False,
                default=1.0,
                default_reason="no side friction",
            ),
            Param(
                "gradient",
                "Slope as rise over length, 0.01 for 1 %.",
                symbol="p",
                default=0.0,
                default_reason="level way",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "wind_force",
                "Wind or other force against the motion.",
                unit="N",
                symbol="F_w",
                default=0.0,
                default_reason="no wind",
                hard_min=0.0,
            ),
            positive("speed", "Speed of travel.", "m/s", "v", required=False),
            efficiency("efficiency", "Efficiency between motor and wheels.", "η"),
            Param(
                "acceleration",
                "Acceleration when starting.",
                unit="m/s**2",
                symbol="a",
                default=0.0,
                default_reason="only steady travel",
                hard_min=0.0,
            ),
            Param(
                "mass_factor",
                "Factor for the turning parts that are accelerated too.",
                symbol="k_m",
                default=1.0,
                default_reason="turning parts not counted",
                hard_min=1.0,
            ),
            positive(
                "adhesion_coefficient",
                "Friction between wheel and rail or floor, to check the grip.",
                None,
                "μ_0",
                required=False,
            ),
            Param(
                "driven_share",
                "Part of the weight on the driven wheels.",
                symbol="x",
                default=1.0,
                default_reason="all wheels driven",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("travel_resistance", "Force needed at constant speed.", "N", "F"),
            Output("rolling_resistance", "Part from rolling and wheel bearings.", "N", "F_r"),
            Output("grade_resistance", "Part from the slope.", "N", "F_p"),
            Output("resistance_coefficient", "Rolling resistance over the load on the wheels.", "1", "w"),
            Output("travel_power", "Motor power at constant speed.", "kW", "P"),
            Output("starting_force", "Force while starting.", "N", "F_a"),
            Output("starting_power", "Motor power at the end of the start.", "kW", "P_a"),
            Output("wheel_torque", "Torque of all driven wheels at constant speed.", "N*m", "T"),
            Output("wheel_speed", "Speed of the wheels.", "rpm", "n"),
            Output("adhesion_limit", "Largest force that the driven wheels can pass on.", "N", "F_0"),
            Output("adhesion_utilization", "Force to be passed on while starting over this limit.", "percent", "U"),
            Output("largest_acceleration", "Acceleration at which the wheels begin to spin.", "m/s**2", "a_max"),
        ),
        formulas=(
            "w = c·(2·f + μ_b·d)/D, tan φ = p, N = m·g·cos φ",
            "F_r = w·N, F_p = m·g·sin φ, F = F_r + F_p + F_w",
            "F_a = F + k_m·m·a, T = F·D/2, n = 60·v/(π·D)",
            "P = F·v/η, P_a = F_a·v/η, g = 9.80665 m/s²",
            "F_0 = μ_0·x·N, U = (F_a − x·F_r)/F_0",
            "a_max = (F_0 + x·F_r − F)/(k_m·m)",
        ),
        assumptions=("Equal wheels, and a resistance that does not depend on speed.",),
        limitations=(
            "The rules for cranes give their own values and factors; none are built in here.",
            "Air resistance of fast vehicles has to be entered as wind_force.",
        ),
        sources=(WHEEL,),
        related=("mechanical/M-7306", "mechanical/M-7307", "mechanical/M-7206"),
        formula=_formula,
    )
)
