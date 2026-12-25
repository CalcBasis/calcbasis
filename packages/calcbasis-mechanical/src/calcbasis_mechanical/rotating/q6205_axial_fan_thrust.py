"""mechanical/Q-6205 — thrust and torque on the rotor of an axial fan."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import EULER, JET_FORCE, circle, scope_error

CALC_ID = "mechanical/Q-6205"


def _formula(v, ctx):
    if v["hub_diameter"] >= v["tip_diameter"]:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the hub must be smaller than the tip.", hint="Check the diameters."
        )
    ring = circle(v["tip_diameter"]) - circle(v["hub_diameter"])
    rise = v["rotor_share"] * v["total_rise"]
    on_blades = rise * ring
    flow, omega = v["flow"] / 3600.0, v["speed"] * math.pi / 30.0
    power = flow * v["total_rise"] / v["hydraulic_efficiency"]
    torque = power / omega
    middle = math.sqrt((v["tip_diameter"] ** 2 + v["hub_diameter"] ** 2) / 8.0) / 1000.0
    around = torque / (v["blades"] * middle)
    swirl = torque / (v["density"] * flow * middle)
    if swirl > omega * middle:
        raise scope_error(
            CALC_ID,
            "the air would turn faster than the rotor.",
            "This pressure needs more speed, a larger wheel or more stages.",
        )
    axial = flow / ring
    if swirl > 0.7 * axial:
        ctx.warn("much_swirl", "Much swirl leaves the rotor: without guide vanes its energy is lost.")
    return {
        "thrust": on_blades + v["hub_pressure_share"] * rise * circle(v["hub_diameter"]),
        "blade_thrust": on_blades / v["blades"],
        "torque": torque,
        "blade_tangential_force": around,
        "power": power / 1000.0,
        "axial_velocity": axial,
        "swirl_velocity": swirl,
        "blade_force": math.hypot(on_blades / v["blades"], around),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Thrust and torque on the rotor of an axial fan",
        version="1.0.0",
        summary="Axial force on the rotor of an axial fan from the pressure rise over blades and hub, with the torque, the force on one blade in both directions and the swirl of the air behind the rotor.",
        keywords=(
            "axial fan thrust",
            "rotor thrust",
            "blade force",
            "bearing axial load fan",
            "轴流风机推力",
            "轴向推力",
            "叶片受力",
            "轴承轴向载荷",
        ),
        inputs=(
            Param(
                "tip_diameter",
                "Diameter over the blades.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hub_diameter", "Diameter of the hub.", unit="mm", symbol="d_h", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("flow", "Flow.", unit="m**3/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "total_rise",
                "Rise of the total pressure over the fan.",
                unit="Pa",
                symbol="Δp_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rotor_share",
                "Rise of the static pressure over the rotor alone, over the rise of the total pressure.",
                symbol="r",
                required=False,
                default=1.0,
                default_reason="no guide vanes, swirl neglected",
                hard_min=0.0,
                hard_max=1.5,
            ),
            Param(
                "hub_pressure_share",
                "Pressure difference over the hub disc, over the static rise of the rotor.",
                symbol="k_h",
                required=False,
                default=1.0,
                default_reason="full difference over a closed hub",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "hydraulic_efficiency",
                "Total pressure rise over the work of the rotor.",
                symbol="η_h",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param("speed", "Speed.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param("blades", "Number of blades.", symbol="z", hard_min=1.0, whole=True),
            Param(
                "density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=1.2,
                default_reason="standard air",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("thrust", "Axial force on the rotor against the flow.", "N", "F_a"),
            Output("blade_thrust", "Axial force on one blade.", "N", "F_1"),
            Output("torque", "Torque on the rotor.", "N*m", "T"),
            Output(
                "blade_tangential_force",
                "Force on one blade in the direction of turning, at the mean radius.",
                "N",
                "F_u",
            ),
            Output("power", "Power that the rotor gives to the air.", "kW", "P"),
            Output("axial_velocity", "Axial velocity between hub and tip.", "m/s", "c_a"),
            Output("swirl_velocity", "Velocity of the swirl behind the rotor at the mean radius.", "m/s", "c_u"),
            Output("blade_force", "Resulting force on one blade.", "N", "F_b"),
        ),
        formulas=(
            "Δp_r = r·Δp_t, F_a = Δp_r·π/4·(D² − d_h²) + k_h·Δp_r·π/4·d_h²",
            "P = Q·Δp_t/η_h, T = P/ω",
            "r_m = √[(D² + d_h²)/8], F_u = T/(z·r_m), c_u = T/(ρ·Q·r_m)",
        ),
        assumptions=(
            "The axial velocity is the same before and behind the rotor.",
            "The air enters without swirl.",
            "The pressure rise is even over the height of the blades.",
        ),
        limitations=(
            "Stall loads the blades unevenly with forces several times as large.",
            "Centrifugal force usually loads the blade root more than the air does.",
        ),
        sources=(
            JET_FORCE,
            EULER,
        ),
        related=(
            "mechanical/Q-6206",
            "mechanical/Q-6104",
            "mechanical/Q-3002",
        ),
        formula=_formula,
    )
)
