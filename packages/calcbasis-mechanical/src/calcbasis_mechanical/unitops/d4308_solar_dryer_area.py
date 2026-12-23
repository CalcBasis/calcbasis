"""mechanical/D-4308 — collector area of a solar dryer."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, IF97, WATER_HEAT, latent_heat, positive, scope_error, share

CALC_ID = "mechanical/D-4308"


def _formula(v, ctx):
    x1, x2 = v["initial_moisture"], v["final_moisture"]
    if not x2 < x1 < 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the final moisture must be lower than the initial one.",
            hint="Both are on wet basis: water over the wet mass.",
        )
    mass, days = v["wet_mass"], v["drying_days"]
    ambient, drying = v["ambient_temperature"], v["drying_temperature"]
    if drying <= ambient:
        raise scope_error(CALC_ID, "the drying air is not warmer than the ambient air.", "Raise drying_temperature.")
    water = mass * (x1 - x2) / (1.0 - x2)
    warm = mass * ((1.0 - x1) * v["solid_specific_heat"] / 1000.0 + x1 * WATER_HEAT) * (drying - ambient)
    need = water * latent_heat(drying) + warm
    efficiency = v["collector_efficiency"] * v["drying_efficiency"]
    if efficiency <= 0.0:
        raise scope_error(CALC_ID, "an efficiency of zero gives no drying.", "Give both efficiencies.")
    area = need / (v["daily_radiation"] * 3600.0 * efficiency * days)
    gain = v["daily_radiation"] * 3600.0 * v["collector_efficiency"] * area / (v["sunshine_hours"] * 3600.0)  # kW
    return {
        "collector_area": area,
        "water_removed": water,
        "heat_needed": need / 1000.0,
        "evaporation_heat": water * latent_heat(drying) / 1000.0,
        "air_flow": gain * 3600.0 / (1.006 * (drying - ambient)),
        "mean_heat_flow": gain,
        "water_per_area_day": water / (area * days),
        "overall_efficiency": water * latent_heat(drying) / (area * days * v["daily_radiation"] * 3600.0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Solar dryer: collector area and air flow",
        version="1.0.0",
        summary=(
            "Collector area and air flow to dry a batch of fruit, grain or timber with the sun in a given number "
            "of days, from the daily radiation and the efficiencies."
        ),
        keywords=(
            "solar dryer",
            "solar collector area",
            "solar drying of crops",
            "daily radiation",
            "solar air heater",
            "太阳能干燥",
            "集热面积",
            "太阳能烘干",
            "日辐照量",
            "空气集热器",
        ),
        inputs=(
            positive("wet_mass", "Wet product in one batch.", "kg", "m_1"),
            share("initial_moisture", "Moisture at the start, on wet basis.", "x_1"),
            share("final_moisture", "Moisture wanted, on wet basis.", "x_2"),
            positive("drying_days", "Days of sun for one batch.", "day", "n_d"),
            positive(
                "daily_radiation", "Radiation on the plane of the collector per day.", "kW*hour/(m**2*day)", "H_d"
            ),
            Param(
                "ambient_temperature",
                "Temperature of the ambient air in the day.",
                unit="degC",
                symbol="t_0",
                hard_min=0.01,
                hard_max=60.0,
            ),
            Param(
                "drying_temperature",
                "Temperature of the air to the product.",
                unit="degC",
                symbol="t_1",
                hard_min=0.01,
                hard_max=120.0,
            ),
            share("collector_efficiency", "Heat gained by the air over the radiation on the collector.", "η_c"),
            share(
                "drying_efficiency",
                "Heat used to warm the product and evaporate water over the heat gained by the air.",
                "η_d",
            ),
            positive(
                "sunshine_hours",
                "Hours of the day in which the radiation comes.",
                "hour",
                "H_s",
                required=False,
                default=8.0,
                default_reason="clear day",
                hard_max=24.0,
            ),
            positive(
                "solid_specific_heat",
                "Specific heat of the dry solid.",
                "J/(kg*K)",
                "c_s",
                required=False,
                default=1500.0,
                default_reason="typical of organic solids",
            ),
        ),
        outputs=(
            Output("collector_area", "Collector area.", "m**2", "A"),
            Output("water_removed", "Water to remove.", "kg", "m_w"),
            Output("heat_needed", "Heat that the product takes up.", "MJ", "Q_n"),
            Output("evaporation_heat", "Part of it that evaporates water.", "MJ", "Q_e"),
            Output("air_flow", "Mean air flow in the sunny hours.", "kg/h", "G"),
            Output("mean_heat_flow", "Mean heat gained by the air in the sunny hours.", "kW", "q"),
            Output("water_per_area_day", "Water removed per area and day.", "kg/(m**2*day)", "R_A"),
            Output("overall_efficiency", "Heat of evaporation over the radiation.", "1", "η_t"),
        ),
        formulas=(
            "m_w = m_1·(x_1 − x_2)/(1 − x_2)",
            "Q_e = m_w·r(t_1)/1000, Q_n = Q_e + m_1·[(1 − x_1)·c_s/1000 + 4.186·x_1]·(t_1 − t_0)/1000",
            "A = 1000·Q_n/(3600·H_d·η_c·η_d·n_d)",
            "q = H_d·η_c·A/H_s, G = 3600·q/[1.006·(t_1 − t_0)]",
            "R_A = m_w/(A·n_d), η_t = 1000·Q_e/(3600·A·n_d·H_d)",
        ),
        assumptions=(
            ("Every day brings the same radiation, and nothing is stored over the night except in the product."),
        ),
        limitations=(
            ("Take the radiation of the month of the harvest, not of the year, and add area for cloudy days."),
            ("The product may take up water again at night if it is not covered."),
        ),
        sources=(
            IF97,
            BALANCE,
        ),
        related=(
            "mechanical/D-4101",
            "mechanical/D-4306",
            "mechanical/D-4102",
        ),
        formula=_formula,
    )
)
