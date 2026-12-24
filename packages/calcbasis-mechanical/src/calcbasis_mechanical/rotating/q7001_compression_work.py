"""mechanical/Q-7001 — work and discharge temperature of gas compression."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import HEAT_RATIO, IDEAL_GAS, KELVIN, R_GAS, isentropic_exponent, one_of, ordered

CALC_ID = "mechanical/Q-7001"


def _formula(v, ctx):
    p1, p2 = v["suction_pressure"], v["discharge_pressure"]
    ordered(CALC_ID, p1, p2)
    ratio, kappa = p2 / p1, isentropic_exponent(v["heat_capacity_ratio"])
    t1 = v["suction_temperature"] + KELVIN
    unit = v["compressibility"] * R_GAS / v["molar_mass"]
    ideal = ratio**kappa
    if one_of(CALC_ID, v, ("polytropic_efficiency", "isentropic_efficiency")) == "polytropic_efficiency":
        exponent = kappa / v["polytropic_efficiency"]
        real = ratio**exponent
    else:
        real = 1.0 + (ideal - 1.0) / v["isentropic_efficiency"]
        exponent = math.log(real) / math.log(ratio)
    work = unit * t1 * (real - 1.0) / kappa
    isentropic = unit * t1 * (ideal - 1.0) / kappa
    t2 = t1 * real - KELVIN
    if t2 > 200.0:
        ctx.warn("hot_discharge", f"The gas leaves at {t2:.4g} °C; most machines need intercooling before that.")
    out = {
        "work": work,
        "discharge_temperature": t2,
        "polytropic_work": unit * t1 * (real - 1.0) / exponent,
        "isentropic_work": isentropic,
        "isothermal_work": unit * t1 * math.log(ratio),
        "isentropic_temperature": t1 * ideal - KELVIN,
        "temperature_exponent": exponent,
        "isentropic_result": isentropic / work,
        "polytropic_result": kappa / exponent,
    }
    if v["mass_flow"] is not None:
        out["gas_power"] = v["mass_flow"] * work / 3600.0
        out["shaft_power"] = out["gas_power"] / v["mechanical_efficiency"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Work and discharge temperature of gas compression",
        version="1.0.0",
        summary="Isothermal, isentropic and polytropic work per kilogram of gas for one compression stage, the real work and discharge temperature with an isentropic or polytropic efficiency, and the power for a mass flow.",
        keywords=(
            "compression work",
            "polytropic head",
            "isentropic head",
            "discharge temperature compressor",
            "gas compressor power",
            "压缩功",
            "多变压头",
            "等熵压头",
            "排气温度",
            "压缩机功率",
        ),
        inputs=(
            Param(
                "suction_pressure",
                "Suction pressure, absolute.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "discharge_pressure",
                "Discharge pressure, absolute.",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "suction_temperature",
                "Temperature at the suction.",
                unit="degC",
                symbol="t_1",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "molar_mass",
                "Molar mass of the gas (28.96 for air).",
                unit="g/mol",
                symbol="M",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            HEAT_RATIO,
            Param(
                "compressibility",
                "Mean compressibility factor.",
                symbol="Z",
                required=False,
                default=1.0,
                default_reason="ideal gas",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "polytropic_efficiency",
                "Polytropic efficiency. Give this or the isentropic one.",
                symbol="η_p",
                required=False,
                hard_min=0.1,
                hard_max=1.0,
            ),
            Param(
                "isentropic_efficiency",
                "Isentropic efficiency.",
                symbol="η_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "mass_flow",
                "Mass flow, for the power.",
                unit="kg/h",
                symbol="m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mechanical_efficiency",
                "Share of the shaft power that reaches the gas.",
                symbol="η_m",
                required=False,
                default=1.0,
                default_reason="losses of bearings, seals and gear not counted",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("work", "Work given to the gas.", "kJ/kg", "w"),
            Output("discharge_temperature", "Temperature at the discharge.", "degC", "t_2"),
            Output("polytropic_work", "Polytropic work (head).", "kJ/kg", "w_p"),
            Output("isentropic_work", "Isentropic work (head).", "kJ/kg", "w_s"),
            Output("isothermal_work", "Isothermal work, the least possible.", "kJ/kg", "w_t"),
            Output("isentropic_temperature", "Discharge temperature without losses.", "degC", "t_2s"),
            Output("temperature_exponent", "Exponent of the pressure ratio for the temperature.", "1", "m_T"),
            Output("isentropic_result", "Isentropic efficiency.", "1", "e_s"),
            Output("polytropic_result", "Polytropic efficiency.", "1", "e_p"),
            Output("gas_power", "Power given to the gas.", "kW", "P_g"),
            Output("shaft_power", "Shaft power.", "kW", "P"),
        ),
        formulas=(
            "r = p_2/p_1, κ = (k − 1)/k, R = 8.314463/M",
            "w_t = Z·R·T_1·ln r",
            "w_s = Z·R·T_1·(r^κ − 1)/κ, T_2s = T_1·r^κ",
            "m_T = κ/η_p, T_2 = T_1·r^m_T = T_1 + (T_2s − T_1)/η_s",
            "w = Z·R·(T_2 − T_1)/κ, w_p = Z·R·T_1·(r^m_T − 1)/m_T",
            "e_s = w_s/w, e_p = w_p/w",
            "P_g = m·w/3600, P = P_g/η_m",
        ),
        assumptions=(
            "Constant ratio of specific heats and constant compressibility factor over the compression.",
            "No heat passes through the casing; change of velocity and height is left out.",
        ),
        limitations=(
            "Near the critical point or at high pressure the simple factor Z is not enough: use real gas properties.",
            "One stage without cooling. For several stages see mechanical/Q-7009.",
        ),
        sources=(IDEAL_GAS,),
        related=(
            "mechanical/Q-7002",
            "mechanical/Q-7009",
            "mechanical/Q-7008",
            "mechanical/F-9304",
        ),
        formula=_formula,
    )
)
