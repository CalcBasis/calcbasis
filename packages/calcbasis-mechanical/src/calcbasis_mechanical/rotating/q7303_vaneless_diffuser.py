"""mechanical/Q-7303 — vaneless diffuser of a centrifugal compressor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import COMPRESSIBLE_VORTEX, HEAT_RATIO, bisect, scope_error

CALC_ID = "mechanical/Q-7303"


def _formula(v, ctx):
    k, angle, mach = v["heat_capacity_ratio"], math.radians(v["inlet_angle"]), v["inlet_mach"]
    # velocities over the largest velocity √(2·c_p·T_0), so that T/T_0 = 1 − c²
    whole = 0.5 * (k - 1.0) * mach**2
    speed = math.sqrt(whole / (1.0 + whole))
    swirl, radial = speed * math.cos(angle), speed * math.sin(angle)
    share = (1.0 - speed**2) ** (k / (k - 1.0))  # static over total pressure at the inlet
    kept = 1.0 - v["total_pressure_loss"] * (1.0 - share)
    around = swirl / v["radius_ratio"]

    def stream(c):
        return (1.0 - around**2 - c**2) ** (1.0 / (k - 1.0)) * c

    wanted = (1.0 - speed**2) ** (1.0 / (k - 1.0)) * radial / (v["radius_ratio"] * v["width_ratio"] * kept)
    # the stream is densest where the radial velocity reaches the local speed of sound
    densest = math.sqrt((1.0 - around**2) * (k - 1.0) / (k + 1.0))
    if radial >= math.sqrt(0.5 * (k - 1.0) * (1.0 - speed**2)):
        raise scope_error(
            CALC_ID, "the gas crosses the inlet section faster than sound.", "Lower inlet_mach or inlet_angle."
        )
    if stream(densest) < wanted:
        raise scope_error(
            CALC_ID, "the outlet section is too narrow for the flow.", "Raise width_ratio or lower the loss."
        )
    out_radial = bisect(lambda c: stream(c) - wanted, 0.0, densest)
    leaving = math.hypot(around, out_radial)
    ratio = kept * (1.0 - leaving**2) ** (k / (k - 1.0)) / share
    out = {
        "outlet_mach": leaving * math.sqrt(2.0 / (k - 1.0) / (1.0 - leaving**2)),
        "outlet_angle": math.degrees(math.atan2(out_radial, around)),
        "pressure_ratio": ratio,
        "pressure_recovery": (ratio - 1.0) * share / (1.0 - share),
        "velocity_ratio": leaving / speed,
    }
    if v["inlet_pressure"] is not None:
        out["outlet_pressure"] = ratio * v["inlet_pressure"]
    if v["inlet_angle"] < 15.0:
        ctx.warn("flat_flow", "The gas enters at a flat angle: such diffusers tend to rotating stall.")
    if ratio < 1.0:
        ctx.warn("no_recovery", "The pressure falls in this diffuser.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Vaneless diffuser of a centrifugal compressor",
        version="1.0.0",
        summary="Mach number, flow angle and static pressure of a gas behind a vaneless diffuser from the state at its inlet, the radius ratio and the width ratio, with the pressure recovery and, on request, a loss of total pressure.",
        keywords=(
            "vaneless diffuser",
            "pressure recovery",
            "diffuser Mach number",
            "radius ratio",
            "free vortex gas",
            "无叶扩压器",
            "压力恢复系数",
            "出口马赫数",
            "半径比",
        ),
        inputs=(
            Param("inlet_mach", "Mach number at the inlet of the diffuser.", symbol="M_2", hard_min=0.01, hard_max=2.0),
            Param(
                "inlet_angle",
                "Angle of the velocity against the circumference at the inlet.",
                unit="deg",
                symbol="α_2",
                hard_min=1.0,
                hard_max=90.0,
            ),
            Param("radius_ratio", "Outlet radius over inlet radius.", symbol="R", hard_min=1.0, hard_max=5.0),
            Param(
                "width_ratio",
                "Outlet width over inlet width.",
                symbol="B",
                required=False,
                default=1.0,
                default_reason="parallel walls",
                hard_min=0.2,
                hard_max=5.0,
            ),
            HEAT_RATIO,
            Param(
                "total_pressure_loss",
                "Loss of total pressure over the difference of total and static pressure at the inlet.",
                symbol="ω",
                required=False,
                default=0.0,
                default_reason="no friction",
                hard_min=0.0,
                hard_max=0.9,
            ),
            Param(
                "inlet_pressure",
                "Absolute static pressure at the inlet.",
                unit="kPa",
                symbol="p_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("outlet_mach", "Mach number at the outlet.", "1", "M_3"),
            Output("outlet_angle", "Angle of the velocity against the circumference at the outlet.", "deg", "α_3"),
            Output("pressure_ratio", "Static outlet pressure over static inlet pressure.", "1", "p_3/p_2"),
            Output("outlet_pressure", "Static pressure at the outlet.", "kPa", "p_3"),
            Output(
                "pressure_recovery",
                "Rise of the static pressure over the difference of total and static pressure at the inlet.",
                "1",
                "C_p",
            ),
            Output("velocity_ratio", "Outlet velocity over inlet velocity.", "1", "c_3/c_2"),
        ),
        formulas=(
            "c_u3 = c_u2/R",
            "ρ_3·c_m3·R·B = ρ_2·c_m2",
            "p_03 = p_02 − ω·(p_02 − p_2), T_03 = T_02",
            "C_p = (p_3 − p_2)/(p_02 − p_2)",
        ),
        assumptions=(
            "The gas is ideal and gains no heat.",
            "The swirl keeps its moment, so wall friction acts only through the loss of total pressure that you give.",
            "The flow is even over the width.",
        ),
        limitations=(
            "The angle of rotating stall depends on the width ratio and the Mach number; the warning at 15° is only a first hint.",
            "Wide wheels have uneven outflow and recover less.",
        ),
        sources=(COMPRESSIBLE_VORTEX,),
        related=(
            "mechanical/Q-7301",
            "mechanical/Q-3005",
            "mechanical/Q-7208",
        ),
        formula=_formula,
    )
)
