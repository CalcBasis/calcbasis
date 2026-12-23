"""mechanical/D-4306 — drying of grain in a bin with a deep layer."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    ASHRAE,
    BALANCE,
    PRESSURE,
    PSYCHROLIB,
    air_inputs,
    air_pressure,
    bisect,
    enthalpy,
    humidity_from,
    positive,
    saturated_humidity,
    scope_error,
    share,
    volume,
)

CALC_ID = "mechanical/D-4306"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    t1, w1 = humidity_from(CALC_ID, v, "inlet_", pressure)
    x1, x2 = v["initial_moisture"], v["final_moisture"]
    if x2 >= x1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the final moisture must be lower than the initial one.",
            hint="Both are on wet basis: water over the wet mass.",
        )
    level = v["exhaust_relative_humidity"]

    def humidity(t: float) -> float:
        part = level * saturated_humidity(t, pressure) / (0.621945 + saturated_humidity(t, pressure))
        return 0.621945 * part / (1.0 - part)

    goal = enthalpy(t1, w1)
    if humidity(t1) <= w1:
        raise scope_error(
            CALC_ID,
            "the air enters as humid as the wet grain lets it leave, so it does not dry.",
            "Warm the air or wait for drier weather.",
        )
    t2 = bisect(lambda t: enthalpy(t, humidity(t)) - goal, -60.0, t1)
    w2 = humidity(t2)
    if not w2 - w1 > 1e-6:
        raise scope_error(CALC_ID, "the air takes up hardly any water.", "Check the state of the air.")
    if t2 < 0.0:
        ctx.warn("frost", "The air leaves below 0 °C and the grain may freeze.")
    water = v["grain_mass"] * (x1 - x2) / (1.0 - x2)
    bulk = v["grain_mass"] / v["bulk_density"]
    flow = v["specific_air_flow"] * bulk  # m³/h at the inlet
    dry_air = flow / volume(t1, w1, pressure)
    time = water / (dry_air * (w2 - w1))
    power = flow / 3600.0 * v["fan_pressure"] / 1000.0 / v["fan_efficiency"]
    return {
        "drying_time": time / 24.0,
        "water_removed": water,
        "dry_grain_mass": v["grain_mass"] - water,
        "air_flow": flow,
        "exhaust_temperature": t2,
        "water_per_air": 1000.0 * (w2 - w1),
        "fan_power": power,
        "fan_energy": power * time,
        "energy_per_water": power * time / water,
        "fan_heating": v["fan_pressure"]
        / 1000.0
        / v["fan_efficiency"]
        * volume(t1, w1, pressure)
        / (1.006 + 1.86 * w1),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Drying time of grain in a ventilated bin",
        version="1.0.0",
        summary=(
            "Days to dry a deep layer of grain with air that leaves in balance with the wet grain, from the air "
            "flow, the state of the air and the moisture before and after, with the power and the energy of the "
            "fan."
        ),
        keywords=(
            "grain bin drying",
            "in-bin drying",
            "natural air drying",
            "aeration of grain",
            "deep bed drying time",
            "粮仓通风",
            "就仓干燥",
            "粮食通风干燥",
            "通风降水",
            "机械通风",
        ),
        inputs=(
            positive("grain_mass", "Wet grain in the bin.", "kg", "m_g"),
            positive("bulk_density", "Bulk density of the grain.", "kg/m**3", "ρ_b"),
            Param(
                "initial_moisture",
                "Moisture at the start, on wet basis. Between 0 and 0.9999, or in percent with the unit %.",
                unit="1",
                symbol="x_1",
                hard_min=0.0,
                hard_max=0.9999,
            ),
            share("final_moisture", "Moisture at the end, on wet basis.", "x_2"),
            positive("specific_air_flow", "Air flow per volume of grain, at the inlet state.", "1/hour", "q_a"),
            *air_inputs("inlet_", "air behind the fan and heater, where it enters the grain", "_1"),
            share(
                "exhaust_relative_humidity",
                "Relative humidity of air in balance with the wet grain, from its sorption curve.",
                "φ_e",
                hard_min_exclusive=True,
            ),
            Param(
                "fan_pressure",
                "Pressure the fan must build up for the grain and the ducts.",
                unit="Pa",
                symbol="Δp",
                required=False,
                default=0.0,
                default_reason="fan not counted",
                hard_min=0.0,
            ),
            share(
                "fan_efficiency",
                "Efficiency of the fan with its motor.",
                "η_f",
                required=False,
                default=0.5,
                default_reason="ordinary fan with motor",
                hard_min_exclusive=True,
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("drying_time", "Drying time.", "day", "t_d"),
            Output("water_removed", "Water removed.", "kg", "m_v"),
            Output("dry_grain_mass", "Grain after drying.", "kg", "m_2"),
            Output("air_flow", "Air flow at the inlet.", "m**3/h", "Q"),
            Output("exhaust_temperature", "Temperature of the air that leaves the grain.", "degC", "t_2"),
            Output("water_per_air", "Water taken up per kg of dry air.", "g/kg", "ΔW"),
            Output("fan_power", "Power of the fan.", "kW", "P_f"),
            Output("fan_energy", "Energy of the fan for the whole drying.", "kW*hour", "E_f"),
            Output("energy_per_water", "Fan energy per kg of water.", "kW*hour/kg", "e_f"),
            Output(
                "fan_heating", "Warming of the air by the fan. Count it in the inlet temperature.", "delta_degC", "Δt_f"
            ),
        ),
        formulas=(
            "m_v = m_g·(x_1 − x_2)/(1 − x_2), m_2 = m_g − m_v",
            "Q = q_a·m_g/ρ_b, G = Q/v(t_1, W_1)",
            "h(t_2, W_2) = h(t_1, W_1), φ(t_2, W_2) = φ_e",
            "ΔW = 1000·(W_2 − W_1)",
            "t_d = m_v/[24·G·(W_2 − W_1)]",
            "P_f = Q·Δp/(3600·1000·η_f), E_f = 24·P_f·t_d, e_f = E_f/m_v",
            "Δt_f = Δp·v(t_1, W_1)/[1000·η_f·(1.006 + 1.86·W_1)]",
        ),
        assumptions=(
            (
                "The layer is so deep that the air leaves in balance with the wet grain until the drying front "
                "reaches the top."
            ),
            (
                "Pressure of the air is the same everywhere, and air and water vapour are ideal gases, as in the "
                "relations of the handbook."
            ),
            ("The heat of the grain and its sorption heat above that of water are not counted."),
        ),
        limitations=(
            ("The top of the bin dries last. Compare the time with the safe storage time of the wet grain."),
            ("The weather changes: use the mean state of the air over the drying period."),
        ),
        sources=(
            ASHRAE,
            PSYCHROLIB,
            BALANCE,
        ),
        related=(
            "mechanical/D-1004",
            "mechanical/D-1101",
            "mechanical/D-4101",
        ),
        formula=_formula,
    )
)
