"""mechanical/N-4105 — area of natural smoke vents."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_51251, GRAVITY, ZERO, missing, scope_error
from ._smoke import AIR_HEAT, AMBIENT, CONVECTIVE, HIGHEST_RISE, density

CALC_ID = "mechanical/N-4105"


def _formula(v, ctx):
    mass, rise, ratio, inlet = v["mass_flow"], v["temperature_rise"], v["area_ratio"], v["inlet_area"]
    if (rise is None) == (v["heat_release"] is None):
        raise missing(
            CALC_ID, "the temperature of the smoke is not clear.", "Give either temperature_rise or heat_release."
        )
    if (ratio is None) == (inlet is None):
        raise missing(CALC_ID, "the air inlets are not clear.", "Give either inlet_area or area_ratio.")
    if rise is None:
        rise = 0.5 * v["convective_fraction"] * v["heat_release"] / (mass * AIR_HEAT)
        if rise > HIGHEST_RISE:
            raise scope_error(
                CALC_ID,
                "the smoke would be more than 1000 K warmer than the air.",
                "Check the mass flow against the heat release.",
            )
    if rise < 15.0:
        ctx.warn(
            "cold_smoke",
            "Smoke less than 15 K warmer than the air hardly rises. Vents are not reliable then (clause 4.6.8).",
        )
    cold = v["ambient_temperature"] + ZERO
    hot = cold + rise
    flow = mass / density(v["ambient_temperature"])
    drive = 2.0 * GRAVITY * v["layer_depth"] * rise * cold
    if ratio is None:
        opening = inlet * v["inlet_coefficient"]
        rest = drive - (flow / opening) ** 2 * hot * cold
        if rest <= 0.0:
            raise scope_error(
                CALC_ID,
                "the air inlets are too small for this flow of smoke at any size of vent.",
                f"They need more than {flow * math.sqrt(hot * cold / drive) / v['inlet_coefficient']:.2f} m².",
            )
        area = flow * hot / math.sqrt(rest)
    else:
        area = flow * math.sqrt((hot**2 + ratio**2 * hot * cold) / drive)
        inlet = area / (ratio * v["inlet_coefficient"]) if ratio > 0.0 else None
    out = {}
    if inlet is not None:
        out = {"inlets_needed": inlet, "inlet_speed": flow / inlet}
        if flow / inlet > 3.0:
            ctx.warn("inlet_speed", "The air enters faster than 3 m/s, the limit for natural make-up air.")
    vents = area / v["vent_coefficient"]
    return {
        "vent_area": vents,
        "effective_area": area,
        "temperature_rise_used": rise,
        "vent_flow": 3600.0 * flow * hot / cold,
        "vent_speed": flow * hot / cold / vents,
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Area of natural smoke vents and air inlets (GB 51251)",
        version="1.0.0",
        summary=(
            "Area of the vents through which smoke leaves by its own buoyancy, for given air inlets or a given "
            "ratio of the two, solved without trial after clause 4.6.15 of GB 51251."
        ),
        keywords=(
            "natural smoke vent area",
            "smoke and heat exhaust ventilation",
            "SHEV sizing",
            "air inlet area smoke vents",
            "自然排烟窗面积",
            "自然排烟窗截面积",
            "进气口面积",
            "排烟天窗计算",
        ),
        inputs=(
            Param(
                "mass_flow",
                "Smoke that enters the layer.",
                unit="kg/s",
                symbol="M",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "heat_release",
                "Heat release rate of the fire, for the temperature of the smoke.",
                unit="kW",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            CONVECTIVE,
            Param(
                "temperature_rise",
                "Smoke layer above the air around it, instead of the heat release.",
                unit="delta_degC",
                symbol="Δt_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
                required=False,
            ),
            Param(
                "layer_depth",
                "Depth of the smoke below the vents.",
                unit="m",
                symbol="d_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_area",
                "Area of all air inlets below the smoke.",
                unit="m**2",
                symbol="A_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "area_ratio",
                "Vents over inlets, each area times its flow coefficient, instead of the inlet area.",
                symbol="r_v",
                hard_min=0.0,
                hard_max=100.0,
                required=False,
            ),
            Param(
                "vent_coefficient",
                "Flow coefficient of the vents.",
                symbol="C_v",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                soft_min=0.5,
                soft_max=0.7,
                range_reason="0.5 to 0.7 in the standard",
                default=0.6,
                default_reason="middle of the range of the standard",
            ),
            Param(
                "inlet_coefficient",
                "Flow coefficient of the inlets.",
                symbol="C_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                default=0.6,
                default_reason="value of the standard",
            ),
            AMBIENT,
        ),
        outputs=(
            Output("vent_area", "Area of the vents.", "m**2", "A_v"),
            Output("effective_area", "Area of the vents times their flow coefficient.", "m**2", "A_e"),
            Output("inlets_needed", "Area of the inlets.", "m**2", "A_i"),
            Output("temperature_rise_used", "Smoke layer above the air around it.", "delta_degC", "Δt_u"),
            Output("vent_flow", "Smoke through the vents.", "m**3/h", "V"),
            Output("vent_speed", "Mean speed in the vents.", "m/s", "v_v"),
            Output("inlet_speed", "Mean speed in the inlets.", "m/s", "v_0"),
        ),
        formulas=(
            "Δt_u = Δt_s, or 0.5·χ_c·Q/(1.01·M)",
            "A_e = (M/ρ_0)·[(T² + r_v²·T·T_0)/(2·g·d_b·Δt_u·T_0)]^(1/2) = A_v·C_v",
            (
                "r_v = A_v·C_v/(A_0·C_0); for given inlets A_e² = (M/ρ_0)²·T²/[2·g·d_b·Δt_u·T_0 − "
                "(M/ρ_0)²·T·T_0/(A_0·C_0)²]"
            ),
            "A_i = A_e/(r_v·C_0)",
            "V = 3600·M·T/(ρ_0·T_0)",
            "v_v = V/(3600·A_v)",
            "v_0 = M/(ρ_0·A_i)",
        ),
        assumptions=(
            "There is no wind and the inlets lie below the smoke layer.",
            "T_0 is the temperature of the air and T that of the smoke in kelvin; ρ_0·T_0 = 1.2·293.15.",
        ),
        limitations=(
            "Wind on the side of the vents can hold the smoke back. Put vents on two sides or in the roof.",
            "The area is that of the open cross section, not of the frame (clause 4.3.5).",
            "The areas of clause 4.6.3 are the least values: see mechanical/N-4102.",
        ),
        sources=(GB_51251,),
        related=(
            "mechanical/N-4002",
            "mechanical/N-4102",
            "mechanical/N-4107",
        ),
        formula=_formula,
    )
)
