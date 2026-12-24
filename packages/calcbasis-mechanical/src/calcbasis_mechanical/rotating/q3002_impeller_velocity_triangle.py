"""mechanical/Q-3002 — velocity triangle at the impeller outlet and Euler head."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import EULER, G, scope_error

CALC_ID = "mechanical/Q-3002"


def _formula(v, ctx):
    omega = v["speed"] * math.pi / 30.0
    d2 = v["outlet_diameter"] / 1000.0
    u2 = 0.5 * omega * d2
    cm = v["flow"] / 3600.0 / (math.pi * d2 * v["outlet_width"] / 1000.0 * v["blockage"])
    beta = math.radians(v["blade_angle"])
    cu = v["slip_factor"] * u2 - cm * math.cos(beta) / math.sin(beta)
    inlet = 0.0
    if v["inlet_swirl"] != 0.0:
        if v["inlet_diameter"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: swirl at the inlet needs inlet_diameter.",
                hint="Give the mean diameter of the leading edge.",
            )
        inlet = 0.5 * omega * v["inlet_diameter"] / 1000.0 * v["inlet_swirl"]
    head = (u2 * cu - inlet) / G
    if cu <= 0.0 or head <= 0.0:
        raise scope_error(
            CALC_ID,
            "the blades give no head at this flow.",
            "The flow is too large for the width, the speed or the blade angle.",
        )
    out = {
        "theoretical_head": head,
        "tip_speed": u2,
        "meridional_velocity": cm,
        "tangential_velocity": cu,
        "absolute_velocity": math.hypot(cm, cu),
        "relative_velocity": math.hypot(cm, u2 - cu),
        "absolute_angle": math.degrees(math.atan2(cm, cu)),
        "relative_angle": math.degrees(math.atan2(cm, u2 - cu)),
    }
    if v["hydraulic_efficiency"] is not None:
        out["head"] = v["hydraulic_efficiency"] * head
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Velocity triangle at the impeller outlet and Euler head",
        version="1.0.0",
        summary="Tip speed, flow angles and velocities at the outlet of a radial impeller, the theoretical head after Euler with a slip factor and inlet swirl, and the head with a hydraulic efficiency.",
        keywords=(
            "velocity triangle",
            "Euler head",
            "impeller outlet angle",
            "slip factor",
            "theoretical head",
            "速度三角形",
            "欧拉方程",
            "理论扬程",
            "滑移系数",
            "叶片出口角",
        ),
        inputs=(
            Param(
                "outlet_diameter",
                "Outer diameter of the impeller.",
                unit="mm",
                symbol="D_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outlet_width",
                "Width of the flow passage at the outlet.",
                unit="mm",
                symbol="b_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "blade_angle",
                "Angle of the blade at the outlet, measured from the tangent.",
                unit="deg",
                symbol="β_2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            Param(
                "flow",
                "Flow through the impeller, with the leakage that returns.",
                unit="m**3/h",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed of the shaft.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "slip_factor",
                "One minus the loss of tangential velocity by slip over the tip speed.",
                symbol="σ",
                required=False,
                default=1.0,
                default_reason="no slip: the head of infinitely many blades",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "blockage",
                "Share of the outlet that the blades leave free.",
                symbol="τ_2",
                required=False,
                default=1.0,
                default_reason="thin blades",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "inlet_diameter",
                "Diameter at the blade inlet, only for swirl at the inlet.",
                unit="mm",
                symbol="D_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_swirl",
                "Tangential velocity of the flow before the blades, positive with the rotation.",
                unit="m/s",
                symbol="c_u1",
                required=False,
                default=0.0,
                default_reason="flow enters without swirl",
            ),
            Param(
                "hydraulic_efficiency",
                "Head of the pump over the theoretical head.",
                symbol="η_h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("theoretical_head", "Head given to the liquid by the blades.", "m", "H_t"),
            Output("tip_speed", "Speed of the impeller tip.", "m/s", "u_2"),
            Output("meridional_velocity", "Radial velocity at the outlet.", "m/s", "c_m2"),
            Output("tangential_velocity", "Tangential velocity at the outlet.", "m/s", "c_u2"),
            Output("absolute_velocity", "Absolute velocity at the outlet.", "m/s", "c_2"),
            Output("relative_velocity", "Velocity relative to the impeller.", "m/s", "w_2"),
            Output("absolute_angle", "Angle of the absolute velocity from the tangent.", "deg", "α_2"),
            Output("relative_angle", "Angle of the relative flow from the tangent.", "deg", "β_f"),
            Output("head", "Head with the hydraulic efficiency.", "m", "H"),
        ),
        formulas=(
            "u_2 = π·D_2·N, c_m2 = Q/(π·D_2·b_2·τ_2)",
            "c_u2 = σ·u_2 − c_m2/tan β_2",
            "H_t = (u_2·c_u2 − u_1·c_u1)/g",
            "c_2 = √(c_m2² + c_u2²), w_2 = √(c_m2² + (u_2 − c_u2)²)",
            "tan α_2 = c_m2/c_u2, tan β_f = c_m2/(u_2 − c_u2)",
            "H = η_h·H_t",
        ),
        assumptions=(
            "The flow is even over the outlet width.",
            "The slip is taken off the tangential velocity as a share of the tip speed.",
        ),
        limitations=(
            "The default without slip gives too much head: with few blades the real tangential velocity is clearly lower.",
            "Does not find the efficiency.",
        ),
        sources=(EULER,),
        related=(
            "mechanical/Q-1001",
            "mechanical/P-338",
        ),
        formula=_formula,
    )
)
