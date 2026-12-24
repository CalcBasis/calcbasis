"""mechanical/Q-6005 — compressibility of the gas in a high pressure fan."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import HEAT_RATIO, IDEAL_GAS, KELVIN, isentropic_exponent

CALC_ID = "mechanical/Q-6005"


def _formula(v, ctx):
    x = v["pressure_rise"] / 1000.0 / v["inlet_pressure"]
    m = isentropic_exponent(v["heat_capacity_ratio"])
    # expm1 and log1p keep the small differences of an ordinary fan exact.
    rise = math.expm1(m * math.log1p(x))
    factor = rise / (m * x)
    simple = v["flow"] / 3600.0 * v["pressure_rise"] / 1000.0
    warm = 1.0 + rise / v["efficiency"]
    if x > 0.3:
        ctx.warn(
            "compressor",
            "The pressure ratio is above 1.3; this is a compressor rather than a fan. See mechanical/Q-7001.",
        )
    return {
        "compressibility_factor": factor,
        "air_power": factor * simple,
        "simple_air_power": simple,
        "shaft_power": factor * simple / (v["efficiency"] * v["mechanical_efficiency"]),
        "outlet_temperature": (v["inlet_temperature"] + KELVIN) * warm - KELVIN,
        "outlet_flow": v["flow"] * warm / (1.0 + x),
        "pressure_ratio": 1.0 + x,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Compressibility of the gas in a high pressure fan",
        version="1.0.0",
        summary="Air power, shaft power and outlet temperature of a fan or blower with the compression of the gas, and the error of the simple product of flow and pressure.",
        keywords=(
            "fan compressibility factor",
            "high pressure fan power",
            "compressibility coefficient fan",
            "blower isentropic power",
            "压缩性修正系数",
            "高压风机",
            "风机轴功率",
            "压缩性系数",
        ),
        inputs=(
            Param(
                "flow", "Volume flow at the inlet.", unit="m**3/h", symbol="Q_1", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "inlet_pressure",
                "Absolute total pressure at the inlet.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pressure_rise",
                "Total pressure rise of the fan.",
                unit="Pa",
                symbol="Δp",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            HEAT_RATIO,
            Param(
                "inlet_temperature",
                "Temperature at the inlet.",
                unit="degC",
                symbol="t_1",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "efficiency",
                "Isentropic efficiency of the impeller, with the compression counted.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "mechanical_efficiency",
                "Efficiency of bearings and drive.",
                symbol="η_m",
                required=False,
                default=1.0,
                default_reason="not counted",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("compressibility_factor", "Isentropic power over flow times pressure rise.", "1", "k_p"),
            Output("air_power", "Isentropic power with the compression.", "kW", "P_u"),
            Output("simple_air_power", "Flow times pressure rise.", "kW", "P_0"),
            Output("shaft_power", "Shaft power.", "kW", "P"),
            Output("outlet_temperature", "Temperature at the outlet.", "degC", "t_2"),
            Output("outlet_flow", "Volume flow at the outlet.", "m**3/h", "Q_2"),
            Output("pressure_ratio", "Outlet over inlet pressure.", "1", "r"),
        ),
        formulas=(
            "r = 1 + Δp/p_1",
            "k_p = [k/(k − 1)]·[r^((k − 1)/k) − 1]/(r − 1)",
            "P_u = k_p·Q_1·Δp, P = P_u/(η·η_m)",
            "T_2 = T_1·{1 + [r^((k − 1)/k) − 1]/η}, Q_2 = Q_1·T_2/(T_1·r)",
        ),
        assumptions=(
            "Ideal gas; the pressures are total ones, with the velocity at inlet and outlet.",
            "No heat passes through the casing.",
        ),
        limitations=(
            "Test codes define their factor with the polytropic exponent of the test; it lies between this value and 1.",
            "Below about 2 kPa of pressure rise the correction is under 1 %.",
        ),
        sources=(IDEAL_GAS,),
        related=(
            "mechanical/Q-6001",
            "mechanical/Q-6011",
            "mechanical/Q-7001",
            "mechanical/Q-7110",
        ),
        formula=_formula,
    )
)
