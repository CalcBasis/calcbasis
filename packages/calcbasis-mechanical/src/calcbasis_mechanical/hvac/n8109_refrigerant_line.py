"""mechanical/N-8109 — pressure loss of refrigerant lines."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..piping.p303_friction_factor import colebrook
from ._common import GRAVITY, ZERO, missing, own, scope_error

CALC_ID = "mechanical/N-8109"


def _formula(v, ctx):
    slope = v["saturation_slope"]
    parts = v["saturation_temperature"], v["latent_heat"], v["volume_change"]
    if slope is None:
        if None in parts:
            raise missing(
                CALC_ID,
                "the slope of the saturation curve is missing.",
                "Give saturation_slope, or saturation_temperature, latent_heat and volume_change.",
            )
        slope = parts[1] / ((parts[0] + ZERO) * parts[2])
    elif parts != (None, None, None):
        raise scope_error(CALC_ID, "the slope of the saturation curve is given twice.", "Give one of the two ways.")
    d, density = v["inner_diameter"] / 1000.0, v["density"]
    velocity = 4.0 * v["mass_flow"] / (math.pi * d**2 * density)
    if velocity > 60.0:
        raise scope_error(CALC_ID, f"the velocity would be {velocity:.0f} m/s.", "Take a larger pipe.")
    relative = v["roughness"] / v["inner_diameter"]
    if relative > 0.05:
        raise scope_error(CALC_ID, "the pipe is too rough for its diameter.", "Check roughness and inner_diameter.")
    re = velocity * d * density / v["viscosity"]
    factor = 64.0 / re if re <= 2300.0 else colebrook(re, relative)
    if 2300.0 < re < 4000.0:
        ctx.warn("transition", "Between laminar and turbulent flow the friction is uncertain.")
    friction = factor / d * density * velocity**2 / 2.0
    loss = (friction * (v["length"] + v["fitting_length"]) + density * GRAVITY * v["rise"]) / 1000.0
    change = loss / slope
    if abs(change) > 10.0:
        raise scope_error(
            CALC_ID,
            f"the saturation temperature would change by {abs(change):.0f} K.",
            "Take a larger pipe. The method holds for small pressure losses.",
        )
    if change > v["allowed_loss"]:
        ctx.warn("loss_above_limit", "The loss of saturation temperature is above the allowed one. Take a larger pipe.")
    return {
        "pressure_loss": loss,
        "temperature_loss": change,
        "utilization": max(0.0, change / v["allowed_loss"]),
        "velocity": velocity,
        "reynolds": re,
        "friction_factor": factor,
        "unit_loss": friction,
        "slope": slope,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Refrigerant line: pressure loss and loss of saturation temperature",
        version="1.0.1",
        summary=(
            "Pressure loss of a suction, discharge or liquid line with one phase, and the change of the "
            "saturation temperature that it means for the refrigeration cycle."
        ),
        keywords=(
            "suction line sizing",
            "refrigerant pipe pressure drop",
            "saturation temperature loss",
            "discharge line",
            "liquid line",
            "equivalent temperature drop",
            "制冷剂管道",
            "吸气管压降",
            "饱和温度降",
            "排气管",
            "回气管管径",
            "制冷管道水力计算",
        ),
        inputs=(
            Param(
                "mass_flow",
                "Flow of the refrigerant.",
                unit="kg/s",
                symbol="m_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inner_diameter",
                "Inner diameter of the pipe.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("length", "Length of the line.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "fitting_length",
                "Equivalent length of bends, valves and fittings.",
                unit="m",
                symbol="l_f",
                hard_min=0.0,
                default=0.0,
                default_reason="no fittings counted",
            ),
            Param(
                "density",
                "Density of the refrigerant in the line.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "viscosity",
                "Dynamic viscosity of the refrigerant in the line.",
                unit="Pa*s",
                symbol="μ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "roughness",
                "Roughness of the pipe wall.",
                unit="mm",
                symbol="k",
                hard_min=0.0,
                hard_max=1.0,
                default=0.0015,
                default_reason="drawn copper tube; steel pipe has about 0.05 mm",
            ),
            Param(
                "saturation_slope",
                "Change of the saturation pressure per kelvin at this pressure, from a table of the refrigerant.",
                unit="kPa/K",
                symbol="β_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "saturation_temperature",
                "Saturation temperature at this pressure, to find the slope from the evaporation.",
                unit="degC",
                symbol="t_e",
                hard_min=-150.0,
                hard_max=150.0,
                required=False,
            ),
            Param(
                "latent_heat",
                "Heat of evaporation at this pressure.",
                unit="kJ/kg",
                symbol="r_e",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "volume_change",
                "Specific volume of the vapour less that of the liquid.",
                unit="m**3/kg",
                symbol="Δv_e",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "rise",
                "Height of the end of the line above its start; negative if it is lower.",
                unit="m",
                symbol="H",
                default=0.0,
                default_reason="level line",
            ),
            Param(
                "allowed_loss",
                "Allowed loss of saturation temperature.",
                unit="delta_degC",
                symbol="Δt_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=1.0,
                default_reason="common target for suction lines; 0.5 K for discharge lines",
            ),
        ),
        outputs=(
            Output("pressure_loss", "Pressure difference between the ends, with the height.", "kPa", "Δp"),
            Output(
                "temperature_loss",
                "Loss of saturation temperature; negative if the pressure rises.",
                "delta_degC",
                "Δt_s",
            ),
            Output("utilization", "Loss over the allowed loss; 0 if the pressure rises along the line.", "1", "u"),
            Output("velocity", "Velocity.", "m/s", "v"),
            Output("reynolds", "Reynolds number.", "1", "Re"),
            Output("friction_factor", "Friction factor.", "1", "λ"),
            Output("unit_loss", "Friction loss per metre.", "Pa/m", "R"),
            Output("slope", "Slope of the saturation curve that was used.", "kPa/K", "β"),
        ),
        formulas=(
            "v = 4·m_r/(π·d²·ρ)",
            "Re = v·d·ρ/μ",
            "λ = 64/Re for Re ≤ 2300, else 1/√λ = −2·lg[k/(3.7·d) + 2.51/(Re·√λ)]",
            "R = λ/d·ρ·v²/2",
            "Δp = R·(l + l_f) + ρ·g·H",
            "β = β_s or r_e/[(t_e + 273.15)·Δv_e]",
            "Δt_s = Δp/β",
            "u = Δt_s/Δt_a",
        ),
        assumptions=(
            "One phase: only vapour or only liquid. The density does not change much along the line.",
            (
                "The slope of the saturation curve is constant over the small pressure loss (equation of Clausius and "
                "Clapeyron)."
            ),
        ),
        limitations=(
            (
                "Do not use this for wet return lines and for the line behind the expansion valve, which carry liquid "
                "and vapour."
            ),
            (
                "In rising suction and discharge lines the gas must be fast enough to carry the oil. That is not "
                "checked here."
            ),
            (
                "For a liquid line compare the loss of saturation temperature with the subcooling: if it is larger, "
                "the liquid boils before the valve."
            ),
        ),
        sources=(
            own(
                "Friction in a pipe and the slope of the saturation curve",
                "Equations of Darcy and Weisbach and of Colebrook and White, and dp/dT = r/(T·Δv).",
            ),
        ),
        related=(
            "mechanical/N-8001",
            "mechanical/N-8006",
        ),
        formula=_formula,
    )
)
