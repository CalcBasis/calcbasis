"""mechanical/D-4104 — drying in stages with reheating of the air."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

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
    enthalpy,
    humidity_from,
    positive,
    relative_humidity,
    saturated_humidity,
    scope_error,
)

CALC_ID = "mechanical/D-4104"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    t0, w0 = humidity_from(CALC_ID, v, "fresh_", pressure)
    t1, t2, n = v["stage_inlet_temperature"], v["stage_outlet_temperature"], int(v["stages"])
    if not t1 > t2 or t2 < t0:
        raise scope_error(
            CALC_ID,
            "the air must enter each stage hotter than it leaves, and leave no colder than the fresh air.",
            "Check the three temperatures.",
        )
    liquid = WATER_HEAT * v["material_temperature"]
    below = 2501.0 + 1.86 * t2 - liquid

    def outlet(w: float, hot: float) -> float:
        return (1.006 * (hot - t2) + w * (2501.0 + 1.86 * hot - liquid)) / below

    w, first = w0, outlet(w0, t1)
    for stage in range(1, n + 1):
        w = outlet(w, t1)
        if w > saturated_humidity(t2, pressure):
            raise scope_error(
                CALC_ID,
                f"after stage {stage} the air would hold {w:.4g} kg/kg, more than saturated air of {t2:.4g} °C.",
                "Use fewer stages or let the air leave warmer.",
            )
    taken = w - w0
    heat = (enthalpy(t2, w) - enthalpy(t0, w0)) / taken - liquid
    single = (enthalpy(t2, first) - enthalpy(t0, w0)) / (first - w0) - liquid
    air = v["evaporation"] / taken
    humid = relative_humidity(t2, w, pressure)
    if humid > 0.8:
        ctx.warn("humid_exhaust", "The exhaust is above 80 % relative humidity: drying in the last stage becomes slow.")
    return {
        "heat_duty": v["evaporation"] * heat / 3600.0,
        "heat_per_water": heat,
        "saving": 1.0 - heat / single,
        "air_flow": air,
        "air_flow_single_stage": v["evaporation"] / (first - w0),
        "exhaust_humidity": w,
        "exhaust_relative_humidity": humid,
        "first_heater_duty": air * (enthalpy(t1, w0) - enthalpy(t0, w0)) / 3600.0,
        "equal_single_temperature": (1.006 * t2 + w * below - w0 * (2501.0 - liquid)) / (1.006 + 1.86 * w0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Drying with reheating of the air between stages",
        version="1.0.0",
        summary=(
            "Heat and air of a dryer in which the air is heated again between stages to the same limit of "
            "temperature, with the saving against one stage and the inlet temperature that one stage would need "
            "for the same air."
        ),
        keywords=(
            "reheating dryer",
            "multistage drying",
            "intermediate heating",
            "zone dryer",
            "staged drying air",
            "中间再热",
            "多段加热干燥",
            "分段干燥",
            "干燥热耗",
            "多级干燥",
        ),
        inputs=(
            positive("evaporation", "Water evaporated in all stages.", "kg/h", "m_v"),
            *air_inputs("fresh_", "fresh air", "_0"),
            Param(
                "stage_inlet_temperature",
                "Air temperature after each heater, the limit the product stands.",
                unit="degC",
                symbol="t_1",
                hard_min=0.0,
                hard_max=T_HIGH,
            ),
            Param(
                "stage_outlet_temperature",
                "Air temperature after each stage.",
                unit="degC",
                symbol="t_2",
                hard_min=0.0,
                hard_max=T_HIGH,
            ),
            Param(
                "stages",
                "Number of stages, each with its heater.",
                unit="1",
                symbol="n",
                whole=True,
                hard_min=1,
                hard_max=50,
            ),
            Param(
                "material_temperature",
                "Temperature at which the water enters with the material.",
                unit="degC",
                symbol="t_m",
                required=False,
                default=20.0,
                default_reason="material at room temperature",
                hard_min=0.0,
                hard_max=100.0,
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("heat_duty", "Heat of all heaters.", "kW", "q"),
            Output("heat_per_water", "Heat per kg of water evaporated.", "kJ/kg", "e_w"),
            Output("saving", "Heat saved against one stage with the same temperatures.", "1", "y_s"),
            Output("air_flow", "Dry air.", "kg/h", "G_0"),
            Output("air_flow_single_stage", "Dry air that one stage would need.", "kg/h", "G_s"),
            Output("exhaust_humidity", "Humidity of the exhaust.", "1", "W_n"),
            Output("exhaust_relative_humidity", "Relative humidity of the exhaust.", "1", "φ_2"),
            Output("first_heater_duty", "Heat of the first heater.", "kW", "q_1"),
            Output(
                "equal_single_temperature",
                "Inlet temperature with which one stage would do with the same air.",
                "degC",
                "t_e",
            ),
        ),
        formulas=(
            "W_i = [1.006·(t_1 − t_2) + W_{i−1}·(2501 + 1.86·t_1 − 4.186·t_m)]/(2501 + 1.86·t_2 − 4.186·t_m), i = 1 … n",
            "h(t, W) = 1.006·t + W·(2501 + 1.86·t)",
            "G_0 = m_v/(W_n − W_0), G_s = m_v/(W_1 − W_0)",
            "e_w = [h(t_2, W_n) − h(t_0, W_0)]/(W_n − W_0) − 4.186·t_m, q = m_v·e_w/3600",
            "y_s = 1 − e_w/e_w(n = 1)",
            "φ_2 = p·W_n/[(0.621945 + W_n)·p_s(t_2)]",
            "q_1 = G_0·[h(t_1, W_0) − h(t_0, W_0)]/3600",
            "t_e = [1.006·t_2 + W_n·(2501 + 1.86·t_2 − 4.186·t_m) − W_0·(2501 − 4.186·t_m)]/(1.006 + 1.86·W_0)",
        ),
        assumptions=(
            ("The dryer loses no heat, and the dry material leaves as cold as it came."),
            (
                "Pressure of the air is the same everywhere, and air and water vapour are ideal gases, as in the "
                "relations of the handbook."
            ),
            ("Liquid water carries 4.186 kJ/(kg·K) above 0 °C."),
        ),
        limitations=(
            ("Moister air dries more slowly in the last stages."),
            ("Heat losses and the heat in the product add to the duty, see mechanical/D-4101."),
        ),
        sources=(
            ASHRAE,
            PSYCHROLIB,
            BALANCE,
        ),
        related=(
            "mechanical/D-4103",
            "mechanical/D-4101",
            "mechanical/D-1007",
        ),
        formula=_formula,
    )
)
