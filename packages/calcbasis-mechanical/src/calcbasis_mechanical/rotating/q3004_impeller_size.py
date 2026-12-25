"""mechanical/Q-3004 — main dimensions of a pump impeller."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import IMPELLER_SIZE, SLIP_NASA, G, scope_error

CALC_ID = "mechanical/Q-3004"


def _formula(v, ctx):
    beta = math.radians(v["blade_angle"])
    phi = v["flow_coefficient"]
    slip = 1.0 - math.sqrt(math.sin(beta)) / v["blades"] ** 0.7
    work = slip - phi * math.cos(beta) / math.sin(beta)
    if work < 0.05:
        raise scope_error(
            CALC_ID, "the impeller gives next to no head.", "Lower flow_coefficient or raise blades or blade_angle."
        )
    euler = G * v["head"] / v["hydraulic_efficiency"]
    tip = math.sqrt(euler / work)
    diameter = 60.0 * tip / (math.pi * v["speed"])
    free = 1.0 - v["blades"] * v["blade_thickness"] / 1000.0 / (math.pi * diameter * math.sin(beta))
    if free < 0.3:
        raise scope_error(CALC_ID, "the blades fill most of the outlet.", "Check blades and blade_thickness.")
    width = v["flow"] / 3600.0 / (v["volumetric_efficiency"] * math.pi * diameter * free * phi * tip)
    if width > 0.5 * diameter:
        raise scope_error(
            CALC_ID,
            "the outlet is wider than half the diameter: this is no radial impeller.",
            "Split the flow or raise phi.",
        )
    return {
        "outlet_diameter": 1000.0 * diameter,
        "outlet_width": 1000.0 * width,
        "tip_speed": tip,
        "slip_factor": slip,
        "head_coefficient": G * v["head"] / tip**2,
        "meridional_velocity": phi * tip,
        "swirl_velocity": euler / tip,
        "outflow_angle": math.degrees(math.atan2(phi * tip, euler / tip)),
        "open_share": free,
        "width_ratio": width / diameter,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Main dimensions of a pump impeller",
        version="1.0.0",
        summary="Outlet diameter and outlet width of a radial impeller for a flow, head and speed from the blade number, the blade angle and a chosen flow coefficient, with the slip factor, the head coefficient and the angle at which the liquid leaves.",
        keywords=(
            "impeller design",
            "outlet diameter",
            "outlet width",
            "blade number",
            "flow coefficient",
            "head coefficient",
            "叶轮设计",
            "叶轮外径",
            "叶轮出口宽度",
            "叶片数",
            "流量系数",
            "扬程系数",
        ),
        inputs=(
            Param("flow", "Flow of the pump.", unit="m**3/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param("head", "Head of one stage.", unit="m", symbol="H", hard_min=0.0, hard_min_exclusive=True),
            Param("speed", "Speed.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param("blades", "Number of blades at the outlet.", symbol="Z", hard_min=3.0, hard_max=40.0, whole=True),
            Param(
                "blade_angle",
                "Blade angle at the outlet, from the tangential direction.",
                unit="deg",
                symbol="β_2",
                hard_min=10.0,
                hard_max=90.0,
            ),
            Param(
                "flow_coefficient",
                "Meridional velocity at the outlet over the tip speed.",
                symbol="φ",
                hard_min=0.01,
                hard_max=0.5,
            ),
            Param("hydraulic_efficiency", "Head over the head after Euler.", symbol="η_h", hard_min=0.3, hard_max=1.0),
            Param(
                "volumetric_efficiency",
                "Flow of the pump over the flow through the impeller.",
                symbol="η_v",
                required=False,
                default=1.0,
                default_reason="no leakage counted",
                hard_min=0.5,
                hard_max=1.0,
            ),
            Param(
                "blade_thickness",
                "Thickness of the blades at the outlet, normal to the blade.",
                unit="mm",
                symbol="s",
                required=False,
                default=0.0,
                default_reason="thin blades",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("outlet_diameter", "Outlet diameter.", "mm", "D_2"),
            Output("outlet_width", "Outlet width.", "mm", "b_2"),
            Output("tip_speed", "Tip speed.", "m/s", "u_2"),
            Output("slip_factor", "Slip factor after Wiesner.", "1", "σ_s"),
            Output("head_coefficient", "Head coefficient g·H/u_2².", "1", "ψ"),
            Output("meridional_velocity", "Meridional velocity at the outlet.", "m/s", "c_m"),
            Output("swirl_velocity", "Tangential velocity of the liquid at the outlet.", "m/s", "c_u"),
            Output("outflow_angle", "Angle of the absolute flow from the tangential direction.", "deg", "α_2"),
            Output("open_share", "Share of the circumference left free by the blades.", "1", "τ"),
            Output("width_ratio", "Outlet width over outlet diameter.", "1", "b_r"),
        ),
        formulas=(
            "σ_s = 1 − √(sin β_2)/Z^0.7",
            "u_2 = √{g·H/[η_h·(σ_s − φ·cot β_2)]}, D_2 = u_2/(π·n)",
            "c_m = φ·u_2, c_u = g·H/(η_h·u_2)",
            "b_2 = Q/(η_v·π·D_2·τ·c_m), τ = 1 − Z·s/(π·D_2·sin β_2)",
        ),
        assumptions=(
            "The liquid enters the impeller without swirl.",
            "The blades reach far enough inward for Wiesner's slip factor without its radius correction.",
            "The meridional velocity is even over the outlet width.",
        ),
        limitations=(
            "This is a first size: the efficiency has to be assumed and checked later.",
            "The inlet, the strength and the shape of the blades between inlet and outlet are not covered.",
            "The head at zero flow and a stable curve need their own check.",
        ),
        sources=(
            IMPELLER_SIZE,
            SLIP_NASA,
        ),
        related=(
            "mechanical/Q-3001",
            "mechanical/Q-3002",
            "mechanical/Q-3003",
        ),
        formula=_formula,
    )
)
