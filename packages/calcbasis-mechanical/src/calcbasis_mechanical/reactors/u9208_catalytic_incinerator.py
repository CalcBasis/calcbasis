"""mechanical/U-9208 — catalytic incinerator."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import ZERO, nonnegative, positive, scope_error, temperature
from ._treatment import INCINERATOR_MANUAL, Burner

CALC_ID = "mechanical/U-9208"


def _formula(v, ctx):
    burner = Burner(v, v["outlet_temperature"])
    if v["outlet_temperature"] <= max(v["gas_temperature"], v["fuel_temperature"]):
        raise scope_error(CALC_ID, "the outlet is colder than the inlet.", "Check the temperatures.")
    if v["fuel_heat"] <= 1.5 * burner.loss * burner.cp * (burner.outlet - burner.reference):
        raise scope_error(CALC_ID, "the fuel is too weak for this temperature.", "Check fuel_heat.")
    need = burner.fuel(v["gas_heat"])
    sensible = burner.cp * (burner.outlet - burner.reference)
    floor = 0.05 * sensible / (v["fuel_heat"] - 0.05 * sensible)
    fuel = max(need, floor)
    if need < 0.0:
        ctx.warn("too_much_heat", "The waste gas releases more heat than needed: lower recovery or add air.")
    elif need < floor:
        ctx.warn("flame_minimum", "The fuel is set by the stable flame, so the outlet gets hotter than wanted.")
    volume = v["gas_flow"] * v["gas_density"] * fuel / v["fuel_density"]
    out = {
        "preheat": burner.preheat,
        "exhaust": burner.exhaust,
        "fuel_flow": volume,
        "fuel_power": volume * v["fuel_density"] * v["fuel_heat"] / 3600.0,
        "flue_flow": v["gas_flow"] + volume,
    }
    inlet = burner.after_burner(fuel)
    if v["ignition_temperature"] is not None and inlet < v["ignition_temperature"]:
        ctx.warn(
            "below_ignition", "The gas reaches the catalyst below the ignition temperature: raise outlet_temperature."
        )
    out["bed_inlet"] = inlet
    out["bed_rise"] = v["outlet_temperature"] - inlet
    out["catalyst_volume"] = out["flue_flow"] * ((60.0 + 459.67) / 1.8) / (25.0 + ZERO) / v["space_velocity"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Catalytic incinerator for waste gas: catalyst volume and preheating",
        version="1.0.0",
        summary=(
            "Auxiliary fuel, temperature before the catalyst, rise in the bed and catalyst volume from the space "
            "velocity for a catalytic incinerator with recuperator, after the EPA cost manual."
        ),
        keywords=(
            "catalytic oxidizer",
            "catalytic incinerator",
            "VOC catalyst volume",
            "space velocity catalyst",
            "light-off temperature",
            "catalyst bed temperature rise",
            "催化燃烧",
            "RCO",
            "CO催化燃烧器",
            "催化剂体积",
            "起燃温度",
            "空速",
            "有机废气",
        ),
        inputs=(
            positive("gas_flow", "Waste gas at 25 °C and 1 atm.", "m**3/h", "q_w"),
            nonnegative(
                "gas_heat",
                "Heat of combustion of the organics per mass of waste gas, lower value (see U-9209).",
                "kJ/kg",
                "h_w",
            ),
            temperature("gas_temperature", "Temperature of the waste gas before the recuperator.", "t_w"),
            Param(
                "recovery",
                "Share of the heat that the recuperator gives back.",
                unit="1",
                symbol="η_h",
                hard_min=0.0,
                hard_max=0.95,
                required=False,
                default=0.0,
                default_reason="no recuperator",
            ),
            Param(
                "outlet_temperature",
                "Temperature after the catalyst.",
                unit="degC",
                symbol="t_o",
                hard_min=100.0,
                hard_max=649.0,
                required=False,
                default=482.0,
                default_reason="900 °F, the value of the example of the manual",
            ),
            Param(
                "space_velocity",
                "Gas at 60 °F (15.6 °C) and 1 atm per catalyst volume and hour. The manual gives 10000 to 60000 for noble metals and 5000 to 15000 for base metals.",
                unit="1/h",
                symbol="S_v",
                hard_min=100.0,
                hard_max=1000000.0,
            ),
            temperature(
                "ignition_temperature", "Temperature that the catalyst needs at its inlet.", "t_i", required=False
            ),
            positive(
                "specific_heat",
                "Mean specific heat capacity of the gas.",
                "kJ/(kg*K)",
                "c_p",
                required=False,
                default=1.03832,
                default_reason="air, value of the example of the manual",
            ),
            Param(
                "loss",
                "Losses as a share of the sensible heat after the combustion.",
                unit="1",
                symbol="f_l",
                hard_min=0.0,
                hard_max=0.5,
                required=False,
                default=0.1,
                default_reason="assumption of the manual",
            ),
            positive(
                "fuel_heat",
                "Lower heating value of the auxiliary fuel.",
                "kJ/kg",
                "h_f",
                required=False,
                default=50013.6,
                default_reason="methane, 21502 Btu/lb",
            ),
            positive(
                "fuel_density",
                "Density of the auxiliary fuel at 25 °C and 1 atm.",
                "kg/m**3",
                "ρ_f",
                required=False,
                default=0.65355,
                default_reason="methane, 0.0408 lb/ft³",
            ),
            temperature(
                "fuel_temperature",
                "Temperature of the fuel, taken as reference.",
                "t_f",
                required=False,
                default=25.0,
                default_reason="surroundings",
            ),
            positive(
                "gas_density",
                "Density of the waste gas at 25 °C and 1 atm.",
                "kg/m**3",
                "ρ_w",
                required=False,
                default=1.18376,
                default_reason="air, 0.0739 lb/ft³",
            ),
        ),
        outputs=(
            Output("preheat", "Temperature of the waste gas after the recuperator.", "degC", "t_p"),
            Output("exhaust", "Temperature of the flue gas after the recuperator.", "degC", "t_e"),
            Output("fuel_flow", "Auxiliary fuel at 25 °C and 1 atm, not less than 5 % of the heat.", "m**3/h", "q_f"),
            Output("fuel_power", "Heat of the auxiliary fuel.", "kW", "P_f"),
            Output("flue_flow", "Flue gas at 25 °C and 1 atm.", "m**3/h", "q_o"),
            Output("bed_inlet", "Temperature before the catalyst.", "degC", "t_b"),
            Output("bed_rise", "Rise of the temperature in the catalyst.", "delta_degC", "Δ t_b"),
            Output("catalyst_volume", "Bulk volume of the catalyst.", "m**3", "V_c"),
        ),
        formulas=(
            "t_p = t_w + η_h·(t_o − t_w), t_e = t_o − (t_p − t_w)",
            (
                "m_f/m_w = [(1 + f_l)·c_p·(t_o − t_f) − c_p·(t_p − t_f) − h_w]/[h_f − (1 + f_l)·c_p·(t_o − t_f)], at "
                "least 5 % of the heat"
            ),
            "q_f = q_w·ρ_w·(m_f/m_w)/ρ_f, q_o = q_w + q_f, P_f = q_f·ρ_f·h_f/3600",
            "t_b = t_f + [c_p·(t_p − t_f) + (m_f/m_w)·h_f]/[(1 + f_l)·c_p·(1 + m_f/m_w)], Δt_b = t_o − t_b",
            "V_c = q_o·(288.71/298.15)/S_v",
        ),
        assumptions=(
            "Dilute organics in air with more than 20 % oxygen.",
            "The burner heats the gas before the catalyst; the organics burn only in the catalyst.",
        ),
        limitations=(
            "The catalyst must not stay above about 650 °C (1200 °F).",
            "Sulphur, silicon, phosphorus and dust poison or cover the catalyst.",
            "The space velocity comes from the maker or from tests with the same organics.",
        ),
        sources=(INCINERATOR_MANUAL,),
        related=(
            "mechanical/U-9207",
            "mechanical/U-9209",
            "mechanical/U-2205",
        ),
        formula=_formula,
    )
)
