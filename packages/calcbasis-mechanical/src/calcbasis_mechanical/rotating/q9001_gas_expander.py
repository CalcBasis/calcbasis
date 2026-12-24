"""mechanical/Q-9001 — power and outlet temperature of a gas expander."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import HEAT_RATIO, IDEAL_GAS, KELVIN, R_GAS, isentropic_exponent

CALC_ID = "mechanical/Q-9001"


def _formula(v, ctx):
    high, low = v["inlet_pressure"], v["outlet_pressure"]
    if low >= high:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the pressure must fall through the expander.",
            hint="Give both as absolute pressures.",
        )
    kappa = isentropic_exponent(v["heat_capacity_ratio"])
    t1 = v["inlet_temperature"] + KELVIN
    heat = v["compressibility"] * R_GAS / v["molar_mass"] / kappa  # kJ/(kg·K)
    drop = 1.0 - (low / high) ** kappa
    left = 1.0 - v["isentropic_efficiency"] * drop
    ideal = heat * t1 * drop
    work = v["isentropic_efficiency"] * ideal
    out = {
        "power": v["mass_flow"] * work * v["mechanical_efficiency"] / 3600.0,
        "outlet_temperature": t1 * left - KELVIN,
        "work": work,
        "isentropic_work": ideal,
        "pressure_ratio": high / low,
    }
    if v["least_outlet_temperature"] is not None:
        needed = (v["least_outlet_temperature"] + KELVIN) / left
        out["needed_inlet_temperature"] = needed - KELVIN
        out["preheat"] = v["mass_flow"] * heat * max(0.0, needed - t1) / 3600.0
        if needed > t1 * (1.0 + 1e-12):
            ctx.warn("outlet_too_cold", "Without heating before the expander the outlet is colder than allowed.")
    if out["outlet_temperature"] < 0.0:
        ctx.warn("below_freezing", "The gas leaves below 0 °C: water, hydrates and brittle steel need attention.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Power and outlet temperature of a gas expander",
        version="1.0.0",
        summary="Power that an expansion turbine or piston expander takes from a gas between two pressures, the temperature at its outlet, and the inlet temperature that keeps the outlet above a limit.",
        keywords=(
            "gas expander",
            "turboexpander power",
            "expansion turbine",
            "pressure letdown",
            "outlet temperature expander",
            "膨胀机",
            "透平膨胀机",
            "余压发电",
            "膨胀出口温度",
            "压差发电",
        ),
        inputs=(
            Param(
                "mass_flow", "Mass flow of the gas.", unit="kg/hour", symbol="m", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "inlet_pressure",
                "Absolute pressure before the expander.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outlet_pressure",
                "Absolute pressure after the expander.",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_temperature",
                "Temperature before the expander.",
                unit="degC",
                symbol="t_1",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "molar_mass", "Molar mass of the gas.", unit="g/mol", symbol="M", hard_min=0.0, hard_min_exclusive=True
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
                hard_max=3.0,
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
                "mechanical_efficiency",
                "Efficiency of gear and generator together.",
                symbol="η_m",
                required=False,
                default=1.0,
                default_reason="power at the shaft",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "least_outlet_temperature",
                "Lowest temperature allowed at the outlet.",
                unit="degC",
                symbol="t_x",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("power", "Power at the coupling or the terminals.", "kW", "P"),
            Output("outlet_temperature", "Temperature after the expander.", "degC", "t_2"),
            Output("work", "Work of each kg of gas.", "kJ/kg", "w"),
            Output("isentropic_work", "Work without losses.", "kJ/kg", "w_s"),
            Output("pressure_ratio", "Pressure before over pressure after.", "1", "r_p"),
            Output(
                "needed_inlet_temperature",
                "Inlet temperature that gives the lowest allowed outlet temperature.",
                "degC",
                "t_n",
            ),
            Output("preheat", "Heat that raises the gas to it.", "kW", "q_v"),
        ),
        formulas=(
            "w_s = (Z·R/M)·T_1·[k/(k − 1)]·[1 − (p_2/p_1)^((k − 1)/k)]",
            "w = η_s·w_s, P = m·w·η_m/3600",
            "T_2 = T_1·{1 − η_s·[1 − (p_2/p_1)^((k − 1)/k)]}",
            "T_n = T_x·T_1/T_2, q_v = m·(Z·R/M)·[k/(k − 1)]·(T_n − T_1)/3600",
        ),
        assumptions=(
            "Constant specific heats; the compressibility factor is a constant mean value.",
            "No heat passes through the casing, and velocities before and after are alike.",
        ),
        limitations=(
            "Natural gas at high pressure also cools by throttling, which this model leaves out. Use enthalpies of the real gas there.",
            "Liquid that forms in the expander is not counted.",
            "The flow through a given machine depends on its nozzles.",
        ),
        sources=(IDEAL_GAS,),
        related=(
            "mechanical/Q-7001",
            "mechanical/P-421",
            "mechanical/P-404",
        ),
        formula=_formula,
    )
)
