"""mechanical/D-4508 — power of microwave or infrared drying."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, IF97, WATER_HEAT, latent_heat, positive, share

CALC_ID = "mechanical/D-4508"


def _formula(v, ctx):
    x1, x2 = v["initial_moisture"], v["final_moisture"]
    if x2 >= x1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the final moisture must be lower than the initial one.",
            hint="Both are on wet basis: water over the wet mass.",
        )
    if v["evaporation_temperature"] < v["feed_temperature"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the material must evaporate no colder than it enters.",
            hint="Check the two temperatures.",
        )
    feed = v["feed_rate"]
    water = feed * (x1 - x2) / (1.0 - x2)
    rise = v["evaporation_temperature"] - v["feed_temperature"]
    warm = feed * ((1.0 - x1) * v["solid_specific_heat"] / 1000.0 + x1 * WATER_HEAT) * rise / 3600.0
    boil = water * latent_heat(v["evaporation_temperature"]) / 3600.0
    absorbed = warm + boil
    emitted = absorbed / v["absorbed_share"]
    electric = emitted / v["generator_efficiency"]
    out = {
        "electric_power": electric,
        "emitted_power": emitted,
        "absorbed_power": absorbed,
        "heating_power": warm,
        "evaporation": water,
        "energy_per_water": electric / water,
        "total_efficiency": boil / electric,
    }
    if v["unit_power"] is not None:
        out["units"] = math.ceil(emitted / v["unit_power"] - 1e-9)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Power for microwave or infrared drying",
        version="1.0.0",
        summary=(
            "Power that a microwave, radio frequency or infrared dryer must emit and draw from the mains to warm "
            "the material and evaporate its water, with the energy per kg of water and the number of generators."
        ),
        keywords=(
            "microwave drying",
            "infrared drying",
            "radio frequency drying",
            "magnetron power",
            "drying energy",
            "微波干燥",
            "红外干燥",
            "射频干燥",
            "微波功率",
            "磁控管数量",
        ),
        inputs=(
            positive("feed_rate", "Wet material.", "kg/h", "F_1"),
            Param(
                "initial_moisture",
                "Moisture at the start, on wet basis. Between 0 and 0.9999, or in percent with the unit %.",
                unit="1",
                symbol="x_1",
                hard_min=0.0,
                hard_max=0.9999,
            ),
            share("final_moisture", "Moisture at the end, on wet basis.", "x_2"),
            Param(
                "feed_temperature",
                "Temperature of the wet material.",
                unit="degC",
                symbol="t_F",
                hard_min=0.0,
                hard_max=200.0,
            ),
            Param(
                "evaporation_temperature",
                "Temperature at which the water evaporates.",
                unit="degC",
                symbol="t_v",
                required=False,
                default=100.0,
                default_reason="boiling at atmospheric pressure",
                hard_min=0.0,
                hard_max=200.0,
            ),
            positive("solid_specific_heat", "Specific heat of the dry solid.", "J/(kg*K)", "c_s"),
            share(
                "absorbed_share",
                "Share of the emitted power that the material absorbs.",
                "η_a",
                hard_min_exclusive=True,
            ),
            share(
                "generator_efficiency", "Emitted power over the power from the mains.", "η_g", hard_min_exclusive=True
            ),
            positive("unit_power", "Emitted power of one generator or lamp.", "kW", "P_u", required=False),
        ),
        outputs=(
            Output("electric_power", "Power from the mains.", "kW", "P_e"),
            Output("emitted_power", "Power emitted by the generators or lamps.", "kW", "P_w"),
            Output("absorbed_power", "Power absorbed by the material.", "kW", "P_a"),
            Output("heating_power", "Part of it that warms the material.", "kW", "q_h"),
            Output("evaporation", "Water evaporated.", "kg/h", "m_v"),
            Output("energy_per_water", "Electricity per kg of water.", "kW*hour/kg", "e_w"),
            Output("total_efficiency", "Heat of evaporation over the power from the mains.", "1", "η_t"),
            Output("units", "Number of generators or lamps.", "1", "n_u"),
        ),
        formulas=(
            "m_v = F_1·(x_1 − x_2)/(1 − x_2)",
            "q_h = F_1·[(1 − x_1)·c_s/1000 + x_1·4.186]·(t_v − t_F)/3600",
            "P_a = q_h + m_v·r(t_v)/3600",
            "P_w = P_a/η_a, P_e = P_w/η_g",
            "e_w = P_e/m_v, η_t = m_v·r(t_v)/(3600·P_e)",
            "n_u = P_w/P_u, rounded up",
        ),
        assumptions=(
            ("All water evaporates at one temperature, and the material leaves at this temperature."),
            ("Air that is blown through takes no heat with it."),
        ),
        limitations=(
            (
                "Bound water needs more heat than free water, and dry material absorbs microwaves less well: "
                "measure the absorbed share at the end of drying too."
            ),
            ("The field is uneven: hot spots may burn the product."),
        ),
        sources=(
            BALANCE,
            IF97,
        ),
        related=(
            "mechanical/D-1101",
            "mechanical/D-4101",
            "mechanical/D-4602",
        ),
        formula=_formula,
    )
)
