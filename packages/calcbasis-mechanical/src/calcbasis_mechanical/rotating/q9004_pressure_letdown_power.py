"""mechanical/Q-9004 — power from the pressure drop at a gas station."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, IDEAL_GAS, KELVIN, R_GAS, scope_error

CALC_ID = "mechanical/Q-9004"


def _formula(v, ctx):
    p1, p2, cp = v["inlet_pressure"], v["outlet_pressure"], v["specific_heat"]
    if p2 >= p1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the outlet pressure must be below the inlet pressure.",
            hint="Give absolute pressures.",
        )
    exponent = v["compressibility"] * R_GAS / (v["molar_mass"] * cp)
    if exponent >= 0.5:
        raise scope_error(CALC_ID, "no gas has so small a specific heat for its molar mass.", "Check both values.")
    fall = v["isentropic_efficiency"] * -math.expm1(exponent * math.log(p2 / p1))
    start = v["inlet_temperature"] + KELVIN
    warm = max(start, (v["least_outlet_temperature"] + KELVIN) / (1.0 - fall))
    stream = v["mass_flow"] / 3600.0 * cp  # kW/K
    drop, heat = warm * fall, stream * (warm - start)
    power = v["generator_efficiency"] * stream * drop
    if warm - KELVIN > 100.0:
        ctx.warn("hot_preheating", "The gas must be heated above 100 °C: use two stages with heating between them.")
    out = {
        "electric_power": power,
        "preheat_temperature": warm - KELVIN,
        "preheat_duty": heat,
        "fuel_power": heat / v["heater_efficiency"],
        "temperature_drop": drop,
        "outlet_temperature": warm - drop - KELVIN,
    }
    if v["throttling_coefficient"] is not None:
        need = v["least_outlet_temperature"] + v["throttling_coefficient"] * (p1 - p2) / 1000.0 - v["inlet_temperature"]
        regulator = stream * max(0.0, need)
        out["regulator_preheat_duty"] = regulator
        if heat - regulator > 1e-9 * stream:
            out["extra_heat_efficiency"] = power / (heat - regulator)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Power from the pressure drop at a gas station",
        version="1.0.0",
        summary="Electric power that a gas expander gives in place of the regulator at a pressure letdown station, the preheating that keeps the gas above a least outlet temperature, and the preheating that the regulator would need.",
        keywords=(
            "turboexpander gas letdown",
            "pressure reduction station power",
            "natural gas preheating",
            "gas expander generator",
            "调压站余压发电",
            "天然气压差发电",
            "预热量",
            "膨胀发电机",
        ),
        inputs=(
            Param(
                "mass_flow", "Mass flow of the gas.", unit="kg/hour", symbol="m", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "inlet_pressure",
                "Absolute pressure before the station.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outlet_pressure",
                "Absolute pressure behind the station.",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_temperature",
                "Temperature of the gas from the pipeline.",
                unit="degC",
                symbol="t_1",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "least_outlet_temperature",
                "Least temperature of the gas behind the station.",
                unit="degC",
                symbol="t_2",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "specific_heat",
                "Specific heat at constant pressure, mean over the range.",
                unit="kJ/(kg*K)",
                symbol="c_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "molar_mass", "Molar mass of the gas.", unit="g/mol", symbol="M", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "compressibility",
                "Compressibility factor of the gas.",
                symbol="Z",
                required=False,
                default=1.0,
                default_reason="ideal gas",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "isentropic_efficiency",
                "Isentropic efficiency of the expander.",
                symbol="η_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "generator_efficiency",
                "Efficiency of gear and generator.",
                symbol="η_g",
                required=False,
                default=1.0,
                default_reason="power at the shaft",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "throttling_coefficient",
                "Fall of temperature per unit of pressure in the regulator.",
                unit="K/MPa",
                symbol="μ_JT",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "heater_efficiency",
                "Efficiency of the heater, for the fuel.",
                symbol="η_h",
                required=False,
                default=1.0,
                default_reason="heat to the gas",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("electric_power", "Power of the generator.", "kW", "P"),
            Output("preheat_temperature", "Temperature of the gas before the expander.", "degC", "t_h"),
            Output("preheat_duty", "Heat for the preheating.", "kW", "Q_h"),
            Output("fuel_power", "Fuel for that heat.", "kW", "Q_f"),
            Output("temperature_drop", "Fall of temperature in the expander.", "K", "ΔT"),
            Output("outlet_temperature", "Temperature behind the expander.", "degC", "t_o"),
            Output(
                "regulator_preheat_duty", "Heat that the regulator needs for the same outlet temperature.", "kW", "Q_r"
            ),
            Output(
                "extra_heat_efficiency",
                "Power over the heat that the expander needs more than the regulator.",
                "1",
                "η_x",
            ),
        ),
        formulas=(
            "θ = (p_2/p_1)^[Z·R/(M·c_p)], ΔT = T_h·η_s·(1 − θ)",
            "T_h = max{T_1, T_2/[1 − η_s·(1 − θ)]}",
            "P = η_g·m·c_p·ΔT, Q_h = m·c_p·(T_h − T_1), Q_f = Q_h/η_h",
            "Q_r = m·c_p·max[0, t_2 + μ_JT·(p_1 − p_2) − t_1], η_x = P/(Q_h − Q_r)",
        ),
        assumptions=(
            "The gas is heated before the expander, in one stage.",
            "Specific heat and compressibility factor are constant means over the range.",
            "The power is taken by the grid at any time.",
        ),
        limitations=(
            "At high pressure the real gas departs from these relations; check the result with an equation of state.",
            "Pressure losses of heater and valves are not counted; take them off the inlet pressure.",
        ),
        sources=(
            IDEAL_GAS,
            BALANCE,
        ),
        related=(
            "mechanical/Q-9001",
            "mechanical/Q-7008",
            "mechanical/P-421",
        ),
        formula=_formula,
    )
)
