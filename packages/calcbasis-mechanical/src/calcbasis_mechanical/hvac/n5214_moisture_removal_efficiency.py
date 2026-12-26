"""mechanical/N-5214 — moisture removed per energy of a dehumidifying unit."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import ALTITUDE, PRESSURE, PSYCHROLIB, air_inputs, air_pressure, enthalpy, humidity_from, own, scope_error

CALC_ID = "mechanical/N-5214"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    t1, w1 = humidity_from(CALC_ID, v, "inlet_", pressure)
    t2, w2 = humidity_from(CALC_ID, v, "outlet_", pressure)
    if w1 - w2 <= 1e-9:
        raise scope_error(
            CALC_ID, "the unit removes no water.", "The outlet air must hold less water than the inlet air."
        )
    power = v["compressor_power"] + v["fan_power"] + v["other_power"] + v["heat_input"] / v["heat_cop"]
    if power <= 1e-9:
        raise scope_error(CALC_ID, "the unit uses no energy.", "Give compressor_power or heat_input.")
    flow = v["air_flow"]
    water = 3600.0 * flow * (w1 - w2)
    total, latent = flow * (enthalpy(t1, w1) - enthalpy(t2, w2)), 2501.0 * flow * (w1 - w2)
    out = {
        "removal_efficiency": water / power,
        "water": water,
        "total_power": power,
        "cooling": total,
        "latent": latent,
        "cop": total / power,
        "latent_ratio": latent / power,
    }
    if v["season_water"] is not None:
        out["season_energy"] = v["season_water"] * power / water
        out["season_hours"] = v["season_water"] / water
    if t2 > t1:
        ctx.warn("outlet_warmer", "The air leaves warmer than it came. The sensible heat burdens the room.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Dehumidifying fresh air unit: water removed per kWh and efficiency",
        version="1.0.0",
        summary=(
            "Water that a fresh air dehumidifier or dehumidifying unit removes from the air, per hour and per "
            "kilowatt hour of all its electricity and heat, its cooling per electricity, and the energy for a "
            "season."
        ),
        keywords=(
            "moisture removal efficiency",
            "MRE",
            "dehumidifier efficiency",
            "liters per kWh",
            "dedicated outdoor air unit efficiency",
            "latent cooling efficiency",
            "单位能耗除湿量",
            "除湿机能效",
            "新风除湿机",
            "除湿量",
            "溶液除湿机组性能系数",
        ),
        inputs=(
            *air_inputs("inlet_", "air before the unit", "_1"),
            *air_inputs("outlet_", "air behind the unit", "_2"),
            Param(
                "air_flow",
                "Mass flow of the air (dry air).",
                unit="kg/s",
                symbol="m_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("compressor_power", "Electric power of the compressors.", unit="kW", symbol="P_1", hard_min=0.0),
            Param(
                "fan_power",
                "Electric power of the fans.",
                unit="kW",
                symbol="P_2",
                hard_min=0.0,
                default=0.0,
                default_reason="fans not counted",
            ),
            Param(
                "other_power",
                "Electric power of pumps, wheel, electric heaters and control.",
                unit="kW",
                symbol="P_3",
                hard_min=0.0,
                default=0.0,
                default_reason="nothing else",
            ),
            Param(
                "heat_input",
                "Heat from outside, such as hot water or steam for the regeneration.",
                unit="kW",
                symbol="Q_h",
                hard_min=0.0,
                default=0.0,
                default_reason="no heat from outside",
            ),
            Param(
                "heat_cop",
                "Heat per electricity to value this heat.",
                symbol="COP_h",
                hard_min=0.1,
                hard_max=30.0,
                default=1.0,
                default_reason="heat counts like electricity",
            ),
            Param(
                "season_water",
                "Water to be removed in a season.",
                unit="kg",
                symbol="M_w",
                hard_min=0.0,
                required=False,
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("removal_efficiency", "Water removed per energy.", "kg/(kW*h)", "MRE"),
            Output("water", "Water removed.", "kg/h", "m_w"),
            Output("total_power", "Energy used, with the heat valued as electricity.", "kW", "P_t"),
            Output("cooling", "Drop of enthalpy of the air.", "kW", "Q_t"),
            Output("latent", "Latent part.", "kW", "Q_l"),
            Output("cop", "Drop of enthalpy per energy.", "1", "COP"),
            Output("latent_ratio", "Latent heat per energy.", "1", "COP_l"),
            Output("season_energy", "Energy for the season.", "kW*h", "E_y"),
            Output("season_hours", "Running time for the season.", "h", "h_y"),
        ),
        formulas=(
            "m_w = 3600·m_a·(W_1 − W_2)",
            "P_t = P_1 + P_2 + P_3 + Q_h/COP_h",
            "MRE = m_w/P_t",
            "Q_t = m_a·(h_1 − h_2)",
            "Q_l = 2501·m_a·(W_1 − W_2)",
            "COP = Q_t/P_t, COP_l = Q_l/P_t",
            "E_y = M_w/MRE, h_y = M_w/m_w",
        ),
        assumptions=("Steady operation with the same mass flow of dry air before and behind the unit.",),
        limitations=(
            ("Values of different units compare only at the same states of the air. Humid warm air gives high values."),
            "For the season use the value at the mean state, not at the design state.",
            (
                "A unit whose outlet air is warm leaves sensible load for other coils. Look at the coefficient of "
                "performance too."
            ),
            "Without the fans the value is too good.",
        ),
        sources=(
            PSYCHROLIB,
            own(
                "Definitions",
                "Water removed and enthalpy drop from the two states of the air, over all energy that goes in.",
            ),
        ),
        related=(
            "mechanical/N-5207",
            "mechanical/D-1009",
            "mechanical/N-5201",
        ),
        formula=_formula,
    )
)
