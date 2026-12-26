"""mechanical/U-9207 — thermal incinerator."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import ZERO, nonnegative, positive, scope_error, temperature
from ._treatment import INCINERATOR_MANUAL, Burner

CALC_ID = "mechanical/U-9207"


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
    hot = (v["outlet_temperature"] + ZERO) / (25.0 + ZERO)
    out["chamber_volume"] = out["flue_flow"] / 3600.0 * v["residence_time"] * hot
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thermal incinerator for waste gas: fuel, chamber volume and temperatures",
        version="1.0.0",
        summary=(
            "Auxiliary fuel of a thermal incinerator with recuperator from the heat balance of the EPA cost "
            "manual, and the combustion chamber for a residence time at the combustion temperature."
        ),
        keywords=(
            "thermal oxidizer",
            "thermal incinerator",
            "VOC destruction",
            "afterburner chamber volume",
            "residence time combustion chamber",
            "auxiliary fuel",
            "recuperative oxidizer",
            "热力燃烧",
            "TO焚烧炉",
            "废气焚烧",
            "停留时间",
            "燃烧室容积",
            "辅助燃料",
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
                "Temperature of the combustion chamber.",
                unit="degC",
                symbol="t_o",
                hard_min=400.0,
                hard_max=1400.0,
                required=False,
                default=871.0,
                default_reason="1600 °F, for 98 % destruction with 0.75 s in the manual",
            ),
            positive(
                "residence_time",
                "Residence time at the temperature of the chamber.",
                "s",
                "τ",
                required=False,
                default=0.75,
                default_reason="for 98 % destruction at 1600 °F in the manual",
            ),
            positive(
                "specific_heat",
                "Mean specific heat capacity of the gas.",
                "kJ/(kg*K)",
                "c_p",
                required=False,
                default=1.06763,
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
            Output("chamber_volume", "Volume of the combustion chamber.", "m**3", "V"),
        ),
        formulas=(
            "t_p = t_w + η_h·(t_o − t_w), t_e = t_o − (t_p − t_w)",
            (
                "m_f/m_w = [(1 + f_l)·c_p·(t_o − t_f) − c_p·(t_p − t_f) − h_w]/[h_f − (1 + f_l)·c_p·(t_o − t_f)], at "
                "least 5 % of the heat"
            ),
            "q_f = q_w·ρ_w·(m_f/m_w)/ρ_f, q_o = q_w + q_f, P_f = q_f·ρ_f·h_f/3600",
            "V = q_o·τ/3600·(t_o + 273.15)/298.15",
        ),
        assumptions=(
            "Dilute organics in air with more than 20 % oxygen, so that no extra air is needed.",
            "One mean heat capacity for all gas streams; the chamber works at about 1 atm.",
        ),
        limitations=(
            "Halogens and sulphur ask for an exhaust above the acid dew point and for a scrubber.",
            "Other compounds can need a higher temperature or a longer time.",
            "The preheat must stay well below the ignition temperature of the organics.",
        ),
        sources=(INCINERATOR_MANUAL,),
        related=(
            "mechanical/U-9209",
            "mechanical/U-9208",
            "mechanical/H-8103",
        ),
        formula=_formula,
    )
)
