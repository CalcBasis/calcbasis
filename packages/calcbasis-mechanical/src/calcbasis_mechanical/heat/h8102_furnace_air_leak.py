"""mechanical/H-8102 — cold air and gas through furnace openings."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._combustion import DOE_HEATING, NASA_GAS, air_heat, need_warm
from ._common import own, positive, scope_error, temperature
from ._convection import GRAVITY

CALC_ID = "mechanical/H-8102"


R_AIR = 287.05
LEAK = own(
    "Flow through an opening between hot gas and cold air",
    "Derived from the difference of the weights of two columns of gas and Bernoulli's equation, summed over the "
    "height of the opening.",
)


def _formula(v, ctx):
    hot, air = v["furnace_temperature"], v["ambient_temperature"]
    flue = v["flue_temperature"] if v["flue_temperature"] is not None else hot
    for name, t in (("furnace_temperature", hot), ("flue_temperature", flue), ("ambient_temperature", air)):
        need_warm(CALC_ID, name, t)
    if hot <= air or flue <= air:
        raise scope_error(CALC_ID, "the furnace is not hotter than the air.", "Check the temperatures.")
    if (v["zero_level"] is None) == (v["draft"] is None):
        raise CalcError("missing_input", f"{CALC_ID}: give zero_level or draft.", hint="Give one of the two.")
    pressure = v["pressure"] * 1000.0
    dense, light = (pressure / (R_AIR * (t + 273.15)) for t in (air, hot))
    lift = (dense - light) * GRAVITY  # Pa per metre
    level = v["zero_level"] if v["zero_level"] is not None else v["draft"] / lift
    b, h, c = v["width"] / 1000.0, v["height"] / 1000.0, v["discharge_coefficient"]

    def flow(density, far, near):
        far, near = max(far, 0.0), max(near, 0.0)
        return c * b * math.sqrt(2.0 * density * lift) * 2.0 / 3.0 * (far**1.5 - near**1.5)

    inward, outward = flow(dense, level, level - h), flow(light, h - level, -level)
    base = air_heat(air)
    share = v["open_share"]
    loss = share * inward * (air_heat(flue) - base) / 1000.0
    out = {
        "air_flow": inward * 3600.0,
        "air_volume": inward / dense * 3600.0,
        "gas_flow": outward * 3600.0,
        "air_loss": loss,
        "gas_loss": share * outward * (air_heat(hot) - base) / 1000.0,
        "zero_level_used": level,
        "draft_bottom": lift * level,
        "draft_top": lift * (level - h),
    }
    if v["available_share"] is not None:
        out["fuel_power"] = loss / v["available_share"]
        if v["hours"] is not None:
            out["yearly_fuel"] = out["fuel_power"] * v["hours"] * 3.6e-3
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cold air drawn into a furnace and hot gas blown out through an opening",
        version="1.0.0",
        summary=(
            "Air that the draught of a furnace draws in through a door or leak below the level of zero pressure, "
            "hot gas that leaves above it, the heat both take and the fuel that makes up for it."
        ),
        keywords=(
            "furnace air infiltration loss",
            "cold air leakage furnace",
            "furnace draft door leakage",
            "stack effect opening",
            "neutral pressure level furnace",
            "炉门吸冷风",
            "冷空气渗入热损失",
            "炉门溢气损失",
            "零压面",
            "炉压与漏风",
            "炉子漏风量",
        ),
        inputs=(
            temperature("furnace_temperature", "Temperature of the gas behind the opening.", "t_f"),
            temperature(
                "flue_temperature",
                "Temperature at which the gas leaves the furnace at the flue; that of the furnace when left out.",
                "t_g",
                required=False,
            ),
            temperature("ambient_temperature", "Temperature of the air outside.", "t_a"),
            positive("width", "Width of the opening.", "mm", "b"),
            positive("height", "Height of the opening.", "mm", "h"),
            Param(
                "zero_level",
                "Height above the bottom of the opening at which the furnace has the pressure of the room; below zero when the whole opening is under pressure.",
                unit="m",
                symbol="z_0",
                required=False,
                hard_min=-100.0,
                hard_max=100.0,
            ),
            Param(
                "draft",
                "Pressure in the furnace below that of the room at the bottom of the opening, in place of zero_level; negative for overpressure.",
                unit="Pa",
                symbol="Δp",
                required=False,
                hard_min=-500.0,
                hard_max=500.0,
            ),
            Param(
                "discharge_coefficient",
                "Flow over that of an ideal opening. The example of the U.S. Department of Energy corresponds to 0.83.",
                unit="1",
                symbol="C",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "pressure",
                "Air pressure.",
                unit="kPa",
                symbol="p",
                hard_min=50.0,
                hard_max=110.0,
                default=101.325,
                default_reason="sea level",
            ),
            Param(
                "open_share",
                "Share of the time the opening is open.",
                unit="1",
                symbol="x_t",
                hard_min=0.0,
                hard_max=1.0,
                default=1.0,
                default_reason="always open",
            ),
            Param(
                "available_share",
                "Share of the fuel heat that stays in the furnace, from mechanical/H-8104.",
                unit="1",
                symbol="η_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.5,
                required=False,
            ),
            Param(
                "hours",
                "Hours at temperature per year.",
                unit="hour",
                symbol="τ",
                hard_min=0.0,
                hard_max=8784.0,
                required=False,
            ),
        ),
        outputs=(
            Output("air_flow", "Air drawn in while open.", "kg/h", "m_a"),
            Output("air_volume", "The same at the temperature of the air outside.", "m**3/h", "V_a"),
            Output("gas_flow", "Hot gas blown out while open.", "kg/h", "m_g"),
            Output("air_loss", "Mean heat to warm the air to the flue temperature.", "kW", "Q_a"),
            Output("gas_loss", "Mean heat that the escaping gas carries.", "kW", "Q_g"),
            Output("zero_level_used", "Level of zero pressure above the bottom of the opening.", "m", "z_u"),
            Output("draft_bottom", "Pressure below that of the room at the bottom.", "Pa", "Δp_b"),
            Output("draft_top", "The same at the top.", "Pa", "Δp_t"),
            Output("fuel_power", "Fuel power that makes up for the air.", "kW", "P"),
            Output("yearly_fuel", "Fuel heat for it per year.", "GJ", "E"),
        ),
        formulas=(
            "ρ_a = p/(R·T_a), ρ_f = p/(R·T_f), R = 287.05 J/(kg·K)",
            "Δp(z) = (ρ_a − ρ_f)·g·(z_u − z), z_u = z_0 or Δp/((ρ_a − ρ_f)·g)",
            "m_a = C·b·∫√(2·ρ_a·Δp) dz where Δp > 0, m_g = C·b·∫√(−2·ρ_f·Δp) dz where Δp < 0",
            "∫√(z_u − z) dz = 2/3·(z_u − z)^(3/2) between the edges",
            "Q_a = x_t·m_a·(i(t_g) − i(t_a)), Q_g = x_t·m_g·(i(t_f) − i(t_a)), i: enthalpy of air",
            "P = Q_a/η_a, E = P·τ, V_a = m_a/ρ_a",
        ),
        assumptions=(
            (
                "Gas and air at rest on both sides, with one temperature each; the furnace gas is as heavy as air of "
                "its temperature."
            ),
            "Both streams pass without mixing in the opening.",
        ),
        limitations=(
            "Burner jets, fans and wind move the level of zero pressure: measure the draught where it counts.",
            (
                "The gas that escapes would have left by the flue anyway; it is a loss only as far as it could have "
                "given more heat, but it burns the steel around the door."
            ),
        ),
        sources=(
            LEAK,
            NASA_GAS,
            DOE_HEATING,
        ),
        related=(
            "mechanical/H-8101",
            "mechanical/H-8103",
            "mechanical/H-8104",
        ),
        formula=_formula,
    )
)
