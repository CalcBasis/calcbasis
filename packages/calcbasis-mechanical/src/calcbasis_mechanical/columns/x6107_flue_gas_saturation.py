"""mechanical/X-6107 — hot gas that is saturated with water in a scrubber."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..unitops._common import boiling_temperature, latent_heat, vapor_pressure
from ._common import R_GAS, ZERO, bisect, inner_fraction, own, positive, scope_error, temperature

CALC_ID = "mechanical/X-6107"


QUENCH = own(
    "Heat balance of a wet scrubber",
    "Derived from the balances of heat and water; vapour pressure and heat of vaporization of water are those of "
    "mechanical/D-1002.",
)
WATER_MASS = 18.015


def _formula(v, ctx):
    dry, hot, total = v["dry_gas"], v["gas_temperature"], v["pressure"]
    if total > 1500.0:
        raise scope_error(CALC_ID, "the calculation covers pressures up to 1500 kPa.", "Check the pressure.")
    before = dry * v["water_fraction"] / (1.0 - v["water_fraction"])
    capacity = dry * v["gas_heat_capacity"] + before * v["steam_heat_capacity"]  # kJ/(h·K)
    top = min(hot, boiling_temperature(CALC_ID, total) - 0.01)
    if top <= 0.0:
        raise scope_error(CALC_ID, "the gas is not warmer than ice.", "Check the temperature.")

    def water(t):
        y = vapor_pressure(t) / total
        return dry * y / (1.0 - y)

    def surplus(t):
        need = WATER_MASS * (latent_heat(t) + 4.19 * (t - v["water_temperature"]))
        return (water(t) - before) * need - capacity * (hot - t) - 3600.0 * v["other_heat"]

    if water(top) <= before:
        raise scope_error(CALC_ID, "the hot gas is saturated already and water condenses.", "Check the water fraction.")
    if surplus(top) < 0.0:
        raise scope_error(CALC_ID, "the gas would leave hotter than it enters.", "Check the heat set free.")
    if surplus(0.01) > 0.0:
        raise scope_error(CALC_ID, "the gas would freeze the water.", "Check the temperatures.")
    t = bisect(surplus, 0.01, top, 80)
    after = water(t)

    def volume(moles, t):
        return moles * R_GAS * (t + ZERO) / total

    return {
        "saturation_temperature": t,
        "evaporated_water": WATER_MASS * (after - before),
        "outlet_water_fraction": after / (dry + after),
        "inlet_volume": volume(dry + before, hot),
        "outlet_volume": volume(dry + after, t),
        "heat_taken": capacity * (hot - t) / 3600.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hot gas in a wet scrubber: saturation temperature and water evaporated",
        version="1.0.0",
        summary=(
            "Temperature to which a hot flue gas cools when it is saturated with water in a quench or wet "
            "scrubber, the water that evaporates, and the volume and water content of the gas behind it."
        ),
        keywords=(
            "adiabatic saturation temperature flue gas",
            "quench water evaporation",
            "wet scrubber outlet temperature",
            "flue gas desulfurization water evaporation",
            "gas volume after quench",
            "saturated flue gas",
            "绝热饱和温度",
            "烟气饱和温度",
            "脱硫塔蒸发水量",
            "烟气急冷",
            "湿法脱硫出口烟温",
            "洗涤塔蒸发水量",
        ),
        inputs=(
            positive("dry_gas", "Flow of the gas without its water.", "kmol/h", "G"),
            inner_fraction("water_fraction", "Mole fraction of water in the hot gas.", "y_1"),
            temperature("gas_temperature", "Temperature of the hot gas.", "t_1"),
            positive("gas_heat_capacity", "Mean molar heat capacity of the dry gas.", "J/(mol*K)", "c_G"),
            positive("steam_heat_capacity", "Mean molar heat capacity of water vapour.", "J/(mol*K)", "c_W"),
            positive(
                "pressure",
                "Absolute pressure in the scrubber.",
                "kPa",
                "P",
                default=101.325,
                default_reason="normal atmosphere",
            ),
            Param(
                "water_temperature",
                "Temperature of the water that is added.",
                unit="degC",
                symbol="t_W",
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "other_heat",
                "Heat set free in the scrubber, for example by a reaction.",
                unit="kW",
                symbol="Q_x",
                hard_min=0.0,
                default=0.0,
                default_reason="none",
            ),
        ),
        outputs=(
            Output("saturation_temperature", "Temperature of the gas when it leaves saturated.", "degC", "t_s"),
            Output("evaporated_water", "Water that evaporates.", "kg/h", "m_E"),
            Output("outlet_water_fraction", "Mole fraction of water in the saturated gas.", "1", "y_2"),
            Output("inlet_volume", "Volume flow of the hot gas.", "m**3/h", "V_1"),
            Output("outlet_volume", "Volume flow of the saturated gas.", "m**3/h", "V_2"),
            Output("heat_taken", "Heat that the gas gives off.", "kW", "Q_G"),
        ),
        formulas=(
            "n_1 = G·y_1/(1 − y_1), y_2 = p_w(t_s)/P, n_2 = G·y_2/(1 − y_2)",
            "Q_G = (G·c_G + n_1·c_W)·(t_1 − t_s)",
            "Q_G + Q_x = (n_2 − n_1)·18.015·[h_v(t_s) + 4.19·(t_s − t_W)], solved for t_s",
            "m_E = 18.015·(n_2 − n_1)",
            "V = (G + n)·R·T/P at t_1 with n_1 and at t_s with n_2",
        ),
        assumptions=(
            "The gas leaves saturated and the scrubber loses no heat.",
            "The water that circulates has reached the saturation temperature; only the water added is colder.",
            "The gas is ideal; heat capacities are mean values that you give.",
        ),
        limitations=(
            "Salts in the liquid lower its vapour pressure and raise the temperature a little.",
            "Droplets carried over and the purge need water as well.",
            (
                "A very hot gas from an incinerator changes its heat capacity much: take the mean between both "
                "temperatures."
            ),
        ),
        sources=(QUENCH,),
        related=(
            "mechanical/D-1004",
            "mechanical/D-1002",
            "mechanical/X-6303",
        ),
        formula=_formula,
    )
)
