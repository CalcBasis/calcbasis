"""mechanical/Q-6202 — blade angles of an axial fan with a free vortex."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import FREE_VORTEX, NASA_SP36, scope_error

CALC_ID = "mechanical/Q-6202"


def _formula(v, ctx):
    tip, hub = v["tip_diameter"] / 1000.0, v["hub_diameter"] / 1000.0
    if hub >= tip:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the hub is not smaller than the rotor.", hint="Check hub_diameter."
        )
    axial = v["flow"] / 3600.0 / (math.pi / 4.0 * (tip**2 - hub**2))
    turns = v["speed"] / 60.0
    work = v["total_pressure"] / (v["density"] * v["blade_efficiency"])  # J/kg
    if math.pi * tip * turns > 340.0 or axial > 150.0:
        raise scope_error(
            CALC_ID, "the velocities are too high for air of constant density.", "Check speed and diameters."
        )

    def triangle(diameter: float) -> tuple[float, float, float, float]:
        """Blade speed, swirl and the two flow angles in degrees."""
        blade = math.pi * diameter * turns
        swirl = work / blade
        return (
            blade,
            swirl,
            math.degrees(math.atan2(blade, axial)),
            math.degrees(math.atan2(blade - swirl, axial)),
        )

    u, cu, before, behind = triangle(hub)
    if cu > 2.0 * u:
        raise scope_error(CALC_ID, "the hub cannot give this pressure.", "Raise the speed or the hub diameter.")
    middle = triangle(math.sqrt(0.5 * (tip**2 + hub**2)))
    outer = triangle(tip)
    first, second = math.hypot(axial, u), math.hypot(axial, u - cu)
    out = {
        "axial_velocity": axial,
        "tip_speed": outer[0],
        "hub_inlet_angle": before,
        "hub_outlet_angle": behind,
        "mean_inlet_angle": middle[2],
        "mean_outlet_angle": middle[3],
        "tip_inlet_angle": outer[2],
        "tip_outlet_angle": outer[3],
        "hub_swirl": cu,
        "guide_angle": math.degrees(math.atan2(cu, axial)),
        "hub_deceleration": second / first,
        "mean_reaction": 1.0 - middle[1] / (2.0 * middle[0]),
        "hub_lift_solidity": 2.0 * cu / math.hypot(axial, u - 0.5 * cu),
        "shaft_power": v["density"] * v["flow"] / 3600.0 * work / 1000.0,
    }
    if v["hub_solidity"] is not None:
        out["hub_diffusion_factor"] = 1.0 - second / first + cu / (2.0 * v["hub_solidity"] * first)
        if out["hub_diffusion_factor"] > 0.6:
            ctx.warn("hub_overloaded", "The diffusion factor at the hub is above 0.6, where losses rise fast.")
    if cu > u:
        ctx.warn(
            "turned_past_axial",
            "The blades at the hub turn the flow past the axial direction: raise the speed or the hub.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Blade angles of an axial fan with a free vortex",
        version="1.0.0",
        summary="Velocity triangles, flow angles, degree of reaction and blade loading of an axial fan rotor at the hub, in the middle and at the tip, for equal pressure rise over the whole blade.",
        keywords=(
            "axial fan blade angle",
            "velocity triangle",
            "free vortex",
            "degree of reaction",
            "blade loading",
            "diffusion factor",
            "轴流风机",
            "叶片角",
            "速度三角形",
            "自由涡",
            "反动度",
            "叶片载荷",
        ),
        inputs=(
            Param("flow", "Air flow.", unit="m**3/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "total_pressure",
                "Rise of the total pressure of the fan.",
                unit="Pa",
                symbol="Δp_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "tip_diameter", "Diameter of the rotor.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("hub_diameter", "Diameter of the hub.", unit="mm", symbol="d", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=1.2,
                default_reason="air at 20 °C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "blade_efficiency",
                "Rise of the total pressure over the work of the rotor.",
                symbol="η_h",
                required=False,
                default=0.9,
                default_reason="first estimate",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "hub_solidity",
                "Blade chord over blade spacing at the hub.",
                symbol="σ_h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=4.0,
            ),
        ),
        outputs=(
            Output("axial_velocity", "Axial velocity.", "m/s", "c_m"),
            Output("tip_speed", "Tip speed.", "m/s", "u_t"),
            Output(
                "hub_inlet_angle",
                "Relative flow angle before the blade at the hub, from the axial direction.",
                "deg",
                "β_1h",
            ),
            Output("hub_outlet_angle", "The same behind the blade.", "deg", "β_2h"),
            Output("mean_inlet_angle", "Before the blade at the mean radius.", "deg", "β_1m"),
            Output("mean_outlet_angle", "Behind the blade at the mean radius.", "deg", "β_2m"),
            Output("tip_inlet_angle", "Before the blade at the tip.", "deg", "β_1t"),
            Output("tip_outlet_angle", "Behind the blade at the tip.", "deg", "β_2t"),
            Output("hub_swirl", "Tangential velocity behind the rotor at the hub.", "m/s", "c_uh"),
            Output("guide_angle", "Flow angle into guide vanes at the hub, from the axial direction.", "deg", "α_h"),
            Output("hub_deceleration", "Relative velocity behind over before the blade at the hub.", "1", "w_2/w_1"),
            Output("mean_reaction", "Degree of reaction at the mean radius.", "1", "R_m"),
            Output("hub_lift_solidity", "Lift coefficient times solidity needed at the hub.", "1", "c_L·σ"),
            Output("hub_diffusion_factor", "Diffusion factor at the hub.", "1", "D_F"),
            Output("shaft_power", "Power of the rotor.", "kW", "P"),
        ),
        formulas=(
            "c_m = 4·Q/[π·(D² − d²)], c_u = Δp_t/(ρ·η_h·u)",
            "tan β_1 = u/c_m, tan β_2 = (u − c_u)/c_m, tan α = c_u/c_m",
            "R = 1 − c_u/(2·u)",
            "c_L·σ = 2·c_u/√[c_m² + (u − c_u/2)²]",
            "D_F = 1 − w_2/w_1 + c_u/(2·σ_h·w_1)",
        ),
        assumptions=(
            "The air enters without swirl and leaves with the same axial velocity at every radius.",
            "All radii give the same pressure rise.",
            "The mean radius halves the flow area.",
        ),
        limitations=(
            "The angles are those of the flow; the blade needs incidence and deviation on top.",
            "The gap at the tip and the boundary layers at hub and casing lower pressure and efficiency.",
            "Stall and noise are not covered.",
        ),
        sources=(
            FREE_VORTEX,
            NASA_SP36,
        ),
        related=(
            "mechanical/Q-6205",
            "mechanical/Q-6203",
            "mechanical/Q-7304",
        ),
        formula=_formula,
    )
)
