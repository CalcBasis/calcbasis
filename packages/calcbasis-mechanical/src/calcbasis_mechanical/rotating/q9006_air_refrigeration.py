"""mechanical/Q-9006 — cold from compressed air in an expander."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import AIR_CYCLE, KELVIN, scope_error

CALC_ID = "mechanical/Q-9006"


def _formula(v, ctx):
    low, high = v["low_pressure"], v["high_pressure"]
    before = high - v["pressure_loss"]
    if not low < before:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: no pressure is left for the expander.",
            hint="The high pressure less the loss must exceed the low one.",
        )
    e = (v["heat_capacity_ratio"] - 1.0) / v["heat_capacity_ratio"]
    t1, t3, t5 = (
        v[n] + KELVIN for n in ("compressor_inlet_temperature", "expander_inlet_temperature", "room_temperature")
    )
    hot = t1 * (1.0 + ((high / low) ** e - 1.0) / v["compressor_efficiency"])
    cold = t3 * (1.0 - v["expander_efficiency"] * (1.0 - (low / before) ** e))
    if hot - KELVIN > 1000.0 or cold < 80.0:
        raise scope_error(
            CALC_ID, "the temperatures leave the range of an ideal gas.", "Use stages, or check the pressures."
        )
    if cold >= t5:
        raise scope_error(
            CALC_ID, "the gas behind the expander is not colder than the room.", "Raise the pressure or cool more."
        )
    stream = v["mass_flow"] / 3600.0 * v["specific_heat"]
    compressor, expander = stream * (hot - t1), stream * (t3 - cold)
    net = compressor - v["recovery_efficiency"] * expander
    if net <= 0.0:
        raise scope_error(
            CALC_ID, "the expander would drive the whole cycle.", "The gas before the expander is too hot for a cooler."
        )
    out = {
        "expander_outlet_temperature": cold - KELVIN,
        "cooling_capacity": stream * (t5 - cold),
        "compressor_power": compressor,
        "expander_power": expander,
        "net_power": net,
        "cop": stream * (t5 - cold) / net,
        "compressor_outlet_temperature": hot - KELVIN,
        "cooler_duty": stream * (hot - t3),
    }
    if out["cooler_duty"] < 0.0:
        ctx.warn("heated", "The gas is hotter before the expander than behind the compressor, so the cooler heats it.")
    if hot - KELVIN > 200.0:
        ctx.warn("hot_discharge", "The discharge is hotter than 200 °C: compress in stages with cooling between them.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cold from compressed air in an expander",
        version="1.0.0",
        summary="Outlet temperature, cooling capacity and coefficient of performance of an open gas refrigeration cycle with compressor, cooler and expander, with and without using the power of the expander.",
        keywords=(
            "air cycle refrigeration",
            "turboexpander cooling",
            "reverse Brayton",
            "expander cooling",
            "空气制冷",
            "膨胀制冷",
            "透平膨胀机",
            "逆布雷顿循环",
        ),
        inputs=(
            Param(
                "mass_flow", "Mass flow of the gas.", unit="kg/hour", symbol="m", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "low_pressure",
                "Absolute pressure before the compressor and behind the expander.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "high_pressure",
                "Absolute pressure behind the compressor.",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pressure_loss",
                "Pressure lost in the cooler before the expander.",
                unit="kPa",
                symbol="Δp",
                required=False,
                default=0.0,
                default_reason="no loss",
                hard_min=0.0,
            ),
            Param(
                "compressor_inlet_temperature",
                "Temperature before the compressor.",
                unit="degC",
                symbol="t_1",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "expander_inlet_temperature",
                "Temperature behind the cooler, before the expander.",
                unit="degC",
                symbol="t_3",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "room_temperature",
                "Temperature at which the cold gas leaves the cold room.",
                unit="degC",
                symbol="t_5",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "compressor_efficiency",
                "Isentropic efficiency of the compressor.",
                symbol="η_k",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "expander_efficiency",
                "Isentropic efficiency of the expander.",
                symbol="η_e",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "recovery_efficiency",
                "Share of the expander power that is used.",
                symbol="η_r",
                required=False,
                default=0.0,
                default_reason="power is braked away",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "heat_capacity_ratio",
                "Heat capacity ratio.",
                symbol="k",
                required=False,
                default=1.4,
                default_reason="air",
                hard_min=1.01,
                hard_max=1.7,
            ),
            Param(
                "specific_heat",
                "Specific heat at constant pressure.",
                unit="kJ/(kg*K)",
                symbol="c_p",
                required=False,
                default=1.005,
                default_reason="air",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("expander_outlet_temperature", "Temperature behind the expander.", "degC", "t_4"),
            Output("cooling_capacity", "Cooling capacity down from the temperature of the room.", "kW", "Q_0"),
            Output("compressor_power", "Power of the compressor.", "kW", "P_k"),
            Output("expander_power", "Power of the expander.", "kW", "P_e"),
            Output("net_power", "Power needed after recovery.", "kW", "P_n"),
            Output("cop", "Cooling capacity over net power.", "1", "COP"),
            Output("compressor_outlet_temperature", "Temperature behind the compressor.", "degC", "t_2"),
            Output("cooler_duty", "Heat to the cooler.", "kW", "Q_c"),
        ),
        formulas=(
            "e = (k − 1)/k, T_2 = T_1·{1 + [(p_2/p_1)^e − 1]/η_k}",
            "T_4 = T_3·{1 − η_e·[1 − (p_1/(p_2 − Δp))^e]}",
            "Q_0 = m·c_p·(T_5 − T_4), P_n = m·c_p·[(T_2 − T_1) − η_r·(T_3 − T_4)]",
        ),
        assumptions=(
            "The gas is dry and ideal with a constant specific heat.",
            "The compressor works in one stage without cooling.",
        ),
        limitations=(
            "Water in the air turns to ice behind the expander and warms the outlet: dry the air.",
            "Fans and pumps of the cooler are not counted.",
        ),
        sources=(AIR_CYCLE,),
        related=(
            "mechanical/Q-9001",
            "mechanical/Q-7001",
            "mechanical/Q-7111",
        ),
        formula=_formula,
    )
)
