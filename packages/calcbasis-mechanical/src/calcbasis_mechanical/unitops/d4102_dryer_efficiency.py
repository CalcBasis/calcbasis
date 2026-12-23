"""mechanical/D-4102 — thermal efficiency of a dryer from measured data."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import IF97, INFLIBNET, latent_heat, positive, scope_error

CALC_ID = "mechanical/D-4102"


def _formula(v, ctx):
    latent = latent_heat(v["evaporation_temperature"])
    heat = v["water_evaporated"] * latent
    out = {
        "evaporation_efficiency": heat / v["heat_supplied"],
        "thermal_efficiency": (heat + v["product_heat"]) / v["heat_supplied"],
        "specific_heat_use": v["heat_supplied"] / v["water_evaporated"],
        "latent_heat": latent,
        "evaporation_heat": heat,
    }
    if out["thermal_efficiency"] > 1.0:
        raise scope_error(
            CALC_ID,
            "the dryer would use more heat than it is given.",
            "Check the units, and whether all heat sources are counted.",
        )
    temperatures = [v["air_inlet_temperature"], v["air_outlet_temperature"], v["ambient_temperature"]]
    if any(t is not None for t in temperatures):
        if None in temperatures:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the efficiency from the air needs its inlet, outlet and ambient temperature.",
                hint="Give all three or none.",
            )
        hot, out_temperature, ambient = temperatures
        if not ambient <= out_temperature <= hot or hot == ambient:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the outlet temperature must lie between the ambient and the inlet temperature.",
                hint="Check the order of the three temperatures.",
            )
        out["air_efficiency"] = (hot - out_temperature) / (hot - ambient)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Efficiency of a dryer from measured data",
        version="1.0.0",
        summary=(
            "How much of the heat supplied to a dryer really evaporates water, with the heat used per kg of "
            "water, and the efficiency seen from the temperatures of the air. For comparing dryers and finding "
            "losses."
        ),
        keywords=(
            "dryer efficiency",
            "thermal efficiency dryer",
            "evaporation efficiency",
            "specific energy consumption drying",
            "heat per kg water evaporated",
            "干燥热效率",
            "蒸发效率",
            "单位能耗",
            "干燥器能耗",
            "干燥效率",
        ),
        inputs=(
            positive("water_evaporated", "Water evaporated. Take the same time span as for the heat.", "kg", "m_v"),
            positive("heat_supplied", "Heat supplied to the dryer in that time.", "kJ", "E"),
            Param(
                "evaporation_temperature",
                "Temperature at which the water evaporates, usually that of the product.",
                unit="degC",
                symbol="t_v",
                hard_min=0.01,
                hard_max=340.0,
            ),
            Param(
                "product_heat",
                "Heat that warms the product.",
                unit="kJ",
                symbol="E_p",
                required=False,
                default=0.0,
                default_reason="only the evaporation counts as useful",
                hard_min=0.0,
            ),
            Param(
                "air_inlet_temperature",
                "Temperature of the hot air at the inlet.",
                unit="degC",
                symbol="t_1",
                required=False,
                hard_min=-100.0,
                hard_max=1500.0,
            ),
            Param(
                "air_outlet_temperature",
                "Temperature of the air at the outlet.",
                unit="degC",
                symbol="t_2",
                required=False,
                hard_min=-100.0,
                hard_max=1500.0,
            ),
            Param(
                "ambient_temperature",
                "Temperature of the air before the heater.",
                unit="degC",
                symbol="t_0",
                required=False,
                hard_min=-100.0,
                hard_max=1500.0,
            ),
        ),
        outputs=(
            Output("evaporation_efficiency", "Heat of evaporation over the heat supplied.", "1", "η_v"),
            Output("thermal_efficiency", "The same with the heat of the product.", "1", "η_t"),
            Output("air_efficiency", "Temperature drop of the air over its rise in the heater.", "1", "η_a"),
            Output("specific_heat_use", "Heat supplied per kg of water.", "kJ/kg", "e_h"),
            Output("latent_heat", "Latent heat of the water.", "kJ/kg", "r_v"),
            Output("evaporation_heat", "Heat that evaporates the water.", "kJ", "E_v"),
        ),
        formulas=(
            "E_v = m_v·r(t_v)",
            "η_v = E_v/E, η_t = (E_v + E_p)/E",
            "e_h = E/m_v",
            "η_a = (t_1 − t_2)/(t_1 − t_0)",
        ),
        assumptions=(("The water evaporates at one temperature."),),
        limitations=(
            (
                "The efficiency from the air counts heat lost through the walls as useful and leaves out leaks. A "
                "large gap to the others points to losses."
            ),
            ("A dryer with recirculated air needs the balance of mechanical/D-4101."),
        ),
        sources=(
            INFLIBNET,
            IF97,
        ),
        related=(
            "mechanical/D-4101",
            "mechanical/D-1101",
        ),
        formula=_formula,
    )
)
