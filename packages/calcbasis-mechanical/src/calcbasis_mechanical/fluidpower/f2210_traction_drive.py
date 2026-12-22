"""mechanical/F-2210 — hydraulic drive of a wheeled or tracked vehicle."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import DISPLACEMENT_HINT, efficiency
from ._oil import positive

CALC_ID = "mechanical/F-2210"
G = 9.80665

UFL_WHEELS = Source(
    title="Drive wheel motor torque calculations (EML2322L)",
    publisher="University of Florida, Mechanical and Aerospace Engineering",
    license_status="method_cited",
    url="https://web.mae.ufl.edu/designlab/motors/EML2322L%20Drive%20Wheel%20Motor%20Torque%20Calculations.pdf",
    note="Read for the sum of rolling, grade and acceleration force, the slip limit of a wheel, the table of rolling "
    "coefficients (concrete 0.010 to 0.020, firm grass 0.055, soft sand 0.150) and the example of a 35 lb vehicle.",
)
VEHICLE = Source(
    title="CalcBasis derivation from Newton's law and the power balance of motor and gearbox",
    license_status="own_derivation",
    note="No empirical coefficient is involved besides the rolling and friction coefficients the user gives.",
)


def _formula(v, ctx):
    weight = v["vehicle_mass"] * G
    angle = math.atan(v["grade"])
    rolling = weight * math.cos(angle) * v["rolling_coefficient"]
    climbing = weight * math.sin(angle)
    speed = v["speed"] / 3.6
    if v["acceleration_time"] is not None:
        accelerating = v["vehicle_mass"] * speed / v["acceleration_time"]
    else:
        accelerating = 0.0
    force = rolling + climbing + accelerating + v["pull_force"]
    if force <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: on this downhill grade the vehicle rolls by itself. No result is returned.",
            hint="For holding it back use the braking calculation, mechanical/F-2206.",
        )
    radius = v["wheel_diameter"] / 2000.0
    count = v["driven_wheels"]
    motor = force * radius / count / (v["gear_ratio"] * v["gear_efficiency"])
    wheel_speed = 60.0 * speed / (2.0 * math.pi * radius)
    out = {
        "traction_force": force,
        "rolling_force": rolling,
        "grade_force": climbing,
        "acceleration_force": accelerating,
        "wheel_torque": force * radius / count,
        "motor_torque": motor,
        "wheel_speed": wheel_speed,
        "motor_speed": wheel_speed * v["gear_ratio"],
        "wheel_power": force * speed / 1000.0,
    }
    if v["ground_friction"] is not None:
        limit = v["ground_friction"] * weight * math.cos(angle) * v["driven_weight_share"]
        out["slip_limit"] = limit
        if force > limit:
            ctx.warn(
                "wheels_slip",
                f"The vehicle needs {force:.0f} N, but the wheels slip at {limit:.0f} N. Drive more wheels, put more "
                "weight on them, or ask for less.",
            )
    if v["displacement"] is not None:
        out["pressure_difference"] = 20.0 * math.pi * motor / (v["displacement"] * v["motor_mechanical_efficiency"])
        out["total_flow"] = count * v["displacement"] * out["motor_speed"] / 1000.0 / v["motor_volumetric_efficiency"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic traction drive: tractive force, wheel torque, motor pressure and flow",
        version="1.0.0",
        summary=(
            "Force a vehicle needs to roll, climb, speed up and pull, the torque of each driven wheel, whether the "
            "wheels would slip, and the pressure difference and flow of the hydraulic wheel motors."
        ),
        keywords=(
            "traction drive",
            "wheel motor",
            "tractive effort",
            "gradeability",
            "rolling resistance",
            "drawbar pull",
            "track drive",
            "行走驱动",
            "行走马达",
            "牵引力",
            "爬坡度",
            "滚动阻力",
            "车轮扭矩",
        ),
        inputs=(
            positive("vehicle_mass", "Mass of the loaded vehicle.", "kg", "m"),
            Param(
                "grade",
                "Rise over run of the slope, or in percent with the unit %; negative downhill.",
                symbol="s",
                required=False,
                default=0.0,
                default_reason="level ground",
                hard_min=-1.0,
                hard_max=1.0,
                soft_max=0.6,
                range_reason="steeper than most machines can climb; check the unit",
            ),
            Param(
                "rolling_coefficient",
                "Rolling resistance over weight: about 0.01 to 0.02 on concrete, 0.06 on firm grass, 0.15 in soft "
                "sand.",
                symbol="f_r",
                hard_min=0.0,
                hard_max=1.0,
                soft_max=0.35,
                range_reason="soft sand and dunes reach about 0.3",
            ),
            positive("speed", "Driving speed.", "km/h", "v"),
            positive(
                "acceleration_time",
                "Time to reach that speed from standstill. Left out for steady driving.",
                "s",
                "t_a",
                required=False,
            ),
            Param(
                "pull_force",
                "Force for a trailer or a tool.",
                unit="N",
                symbol="F_z",
                required=False,
                default=0.0,
                default_reason="nothing pulled",
                hard_min=0.0,
            ),
            positive("wheel_diameter", "Rolling diameter of the wheel or the sprocket.", "mm", "D"),
            Param(
                "driven_wheels",
                "Number of driven wheels, each with its own motor.",
                symbol="z",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "ground_friction",
                "Friction coefficient between wheel and ground, for the slip check.",
                symbol="μ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=1.2,
                range_reason="rubber on dry concrete reaches about 1",
            ),
            Param(
                "driven_weight_share",
                "Share of the weight that rests on the driven wheels.",
                symbol="x_G",
                required=False,
                default=1.0,
                default_reason="all wheels driven",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "gear_ratio",
                "Motor speed over wheel speed.",
                symbol="i",
                required=False,
                default=1.0,
                default_reason="motor directly in the wheel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            efficiency(
                "gear_efficiency",
                "Efficiency of the gearbox and the wheel bearings.",
                "η_G",
                required=False,
                default=1.0,
                default_reason="loss left out",
            ),
            positive(
                "displacement",
                f"Displacement of one motor per revolution. {DISPLACEMENT_HINT}",
                "cm**3/rev",
                "V_g",
                required=False,
            ),
            efficiency(
                "motor_mechanical_efficiency",
                "Hydraulic-mechanical efficiency of the motor; lower when starting.",
                "η_hm",
                required=False,
                default=1.0,
                default_reason="loss of the motor left out; take the value of the catalogue",
            ),
            efficiency(
                "motor_volumetric_efficiency",
                "Volumetric efficiency of the motor.",
                "η_v",
                required=False,
                default=1.0,
                default_reason="leakage of the motor left out; take the value of the catalogue",
            ),
        ),
        outputs=(
            Output("traction_force", "Force at the ground to move the vehicle.", "N", "F_t"),
            Output("wheel_torque", "Torque at each driven wheel.", "N*m", "T_w"),
            Output("motor_torque", "Torque of each motor.", "N*m", "T_M"),
            Output("pressure_difference", "Pressure difference over each motor.", "bar", "Δp"),
            Output("total_flow", "Flow for all motors together.", "L/min", "Q"),
            Output("slip_limit", "Force at which the driven wheels slip.", "N", "F_s"),
            Output("wheel_speed", "Speed of the wheels.", "rpm", "n_w"),
            Output("motor_speed", "Speed of the motors.", "rpm", "n_M"),
            Output("wheel_power", "Power at the ground.", "kW", "P"),
            Output("rolling_force", "Share of the rolling resistance.", "N", "F_r", intermediate=True),
            Output("grade_force", "Share of the slope.", "N", "F_g", intermediate=True),
            Output("acceleration_force", "Share of the acceleration.", "N", "F_a", intermediate=True),
        ),
        formulas=(
            "θ = arctan s",
            "F_r = f_r·m·g·cos θ, F_g = m·g·sin θ, F_a = m·v/t_a",
            "F_t = F_r + F_g + F_a + F_z",
            "F_s = μ·x_G·m·g·cos θ",
            "T_w = F_t·D/(2·z), T_M = T_w/(i·η_G)",
            "n_w = v/(π·D), n_M = i·n_w",
            "Δp = 2·π·T_M/(V_g·η_hm), Q = z·V_g·n_M/η_v",
            "P = F_t·v",
        ),
        assumptions=(
            "All driven wheels share the force equally.",
            "Air drag and the turning mass of wheels and motors are left out.",
        ),
        limitations=(
            "Turning on the spot, above all with tracks, can need much more force than driving straight.",
            "Check the start on the steepest slope with the starting efficiency of the motor.",
        ),
        sources=(UFL_WHEELS, VEHICLE),
        related=("mechanical/F-2301", "mechanical/F-2204", "mechanical/F-2206", "mechanical/F-8001"),
        formula=_formula,
    )
)
