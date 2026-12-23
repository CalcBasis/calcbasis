"""mechanical/D-4105 — heat recovered from the exhaust air of a dryer."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    ASHRAE,
    BALANCE,
    PRESSURE,
    PSYCHROLIB,
    T_HIGH,
    WATER_HEAT,
    air_inputs,
    air_pressure,
    bisect,
    enthalpy,
    humidity_from,
    positive,
    saturated_humidity,
    scope_error,
    share,
)

CALC_ID = "mechanical/D-4105"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    t0, w0 = humidity_from(CALC_ID, v, "fresh_", pressure)
    t2, w2 = humidity_from(CALC_ID, v, "exhaust_", pressure)
    if t2 <= t0:
        raise scope_error(CALC_ID, "the exhaust is not warmer than the fresh air.", "Check the two temperatures.")
    t1 = v["heater_outlet_temperature"]
    fresh, exhaust = v["fresh_air_flow"], v["exhaust_air_flow"] or v["fresh_air_flow"]
    c0, c2 = 1.006 + 1.86 * w0, 1.006 + 1.86 * w2
    warm = t0 + v["effectiveness"] * min(fresh * c0, exhaust * c2) * (t2 - t0) / (fresh * c0)
    if t1 is not None and t1 < warm:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the exchanger alone warms the air to {warm:.4g} °C, above the heater outlet.",
            hint="Check the heater outlet temperature.",
        )
    heat = fresh * c0 * (warm - t0)  # kJ/h
    goal = enthalpy(t2, w2) - heat / exhaust

    def content(t: float) -> float:
        """Enthalpy of the cooled exhaust with its condensate."""
        w = min(w2, saturated_humidity(t, pressure))
        return enthalpy(t, w) + (w2 - w) * WATER_HEAT * t

    end = bisect(lambda t: content(t) - goal, min(t0, 0.0), t2)
    water = exhaust * (w2 - min(w2, saturated_humidity(end, pressure)))
    if water > 0.0:
        ctx.warn("condensation", "Water condenses in the exchanger: it needs a drain and a material that resists it.")
    if end < 0.0:
        ctx.warn("frost", "The exhaust would fall below 0 °C and the exchanger may freeze.")
    out = {
        "recovered_heat": heat / 3600.0,
        "preheated_temperature": warm,
        "exhaust_outlet_temperature": end,
        "condensate": water,
        "yearly_energy": heat / 3600.0 * v["hours_per_year"] / v["heater_efficiency"] / 1000.0,
    }
    if t1 is not None:
        out["heater_duty"] = fresh * c0 * (t1 - warm) / 3600.0
        out["saving"] = (warm - t0) / (t1 - t0) if t1 > t0 else 0.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat recovery from dryer exhaust air",
        version="1.0.0",
        summary=(
            "Heat that an air to air exchanger moves from the exhaust of a dryer to its fresh air, with the "
            "preheated temperature, the exhaust after the exchanger, water that condenses, and the fuel saved per "
            "year."
        ),
        keywords=(
            "heat recovery dryer",
            "air to air heat exchanger",
            "exhaust heat",
            "preheat fresh air",
            "energy saving dryer",
            "排气热回收",
            "余热回收",
            "空气预热器",
            "干燥节能",
            "热交换效率",
        ),
        inputs=(
            *air_inputs("fresh_", "fresh air", "_0"),
            positive("fresh_air_flow", "Dry air in the fresh air.", "kg/h", "G_0"),
            *air_inputs("exhaust_", "exhaust air", "_2"),
            positive(
                "exhaust_air_flow",
                "Dry air in the exhaust. Leave it out if it is the same as the fresh air.",
                "kg/h",
                "G_2",
                required=False,
            ),
            share(
                "effectiveness",
                "Temperature effectiveness of the exchanger for dry operation, from its maker: heat moved over the greatest possible.",
                "ε",
            ),
            Param(
                "heater_outlet_temperature",
                "Temperature after the heater, for the share of heat saved.",
                unit="degC",
                symbol="t_1",
                required=False,
                hard_min=0.0,
                hard_max=T_HIGH,
            ),
            share(
                "heater_efficiency",
                "Efficiency of the heater that is relieved.",
                "η_b",
                required=False,
                default=1.0,
                default_reason="energy counted as heat",
                hard_min_exclusive=True,
            ),
            positive(
                "hours_per_year",
                "Operating hours per year.",
                "hour",
                "H_y",
                required=False,
                default=8000.0,
                default_reason="a plant that runs all year",
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("recovered_heat", "Heat recovered.", "kW", "q_r"),
            Output("preheated_temperature", "Fresh air after the exchanger.", "degC", "t_p"),
            Output("exhaust_outlet_temperature", "Exhaust after the exchanger.", "degC", "t_3"),
            Output("condensate", "Water that condenses.", "kg/h", "m_w"),
            Output("heater_duty", "Heat the heater still has to give.", "kW", "q_h"),
            Output("saving", "Share of the heater duty saved.", "1", "y_s"),
            Output("yearly_energy", "Fuel or steam energy saved per year, in MWh.", "MW*hour", "E_y"),
        ),
        formulas=(
            "c_i = 1.006 + 1.86·W_i",
            "t_p = t_0 + ε·min(G_0·c_0, G_2·c_2)·(t_2 − t_0)/(G_0·c_0)",
            "q_r = G_0·c_0·(t_p − t_0)/3600",
            "h(t_3, W_3) + (W_2 − W_3)·4.186·t_3 = h(t_2, W_2) − 3600·q_r/G_2, W_3 = min[W_2, W_s(t_3)]",
            "m_w = G_2·(W_2 − W_3)",
            "q_h = G_0·c_0·(t_1 − t_p)/3600, y_s = (t_p − t_0)/(t_1 − t_0)",
            "E_y = q_r·H_y/(1000·η_b)",
        ),
        assumptions=(
            ("The exchanger loses no heat to its surroundings and does not leak from one side to the other."),
            (
                "Pressure of the air is the same everywhere, and air and water vapour are ideal gases, as in the "
                "relations of the handbook."
            ),
        ),
        limitations=(
            (
                "When water condenses the exchanger moves more heat than the dry effectiveness says, so the "
                "result is on the safe side."
            ),
            ("Dust and fat in the exhaust foul the exchanger. The fan power for its pressure loss is not counted."),
        ),
        sources=(
            ASHRAE,
            PSYCHROLIB,
            BALANCE,
        ),
        related=(
            "mechanical/D-4103",
            "mechanical/D-4101",
            "mechanical/D-1008",
        ),
        formula=_formula,
    )
)
