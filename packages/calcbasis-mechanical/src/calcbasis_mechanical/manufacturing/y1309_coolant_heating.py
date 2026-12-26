"""mechanical/Y-1309 — coolant flow and temperature rise."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import HEAT_BALANCE, one_of

CALC_ID = "mechanical/Y-1309"


def _formula(v, ctx):
    heat = v["cutting_power"] * v["coolant_share"] / 100.0
    store = v["density"] * v["heat_capacity"] / 1e6  # kJ per litre and kelvin
    if one_of(CALC_ID, v, ("allowed_rise", "flow")) == "flow":
        flow, rise = v["flow"], 60.0 * heat / (store * v["flow"])
    else:
        flow, rise = 60.0 * heat / (store * v["allowed_rise"]), v["allowed_rise"]
    if rise > 30.0:
        ctx.warn("hot_coolant", "The coolant gets more than 30 K warmer: raise the flow.")
    net = max(0.0, heat + v["pump_power"] - v["tank_losses"])
    out = {"flow_result": flow, "rise": rise, "coolant_heat": heat, "cooler_power": net}
    if v["tank_volume"] is not None:
        out["tank_rate"] = 3600.0 * net / (store * v["tank_volume"])
        out["turnover"] = v["tank_volume"] / flow
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Coolant flow and temperature rise",
        version="1.0.0",
        summary="Coolant flow for an allowed temperature rise, or the rise for a flow, from the cutting power, with the warming of the tank and the power of the cooler.",
        keywords=(
            "coolant flow",
            "cutting fluid",
            "temperature rise",
            "coolant tank",
            "chiller",
            "切削液流量",
            "切削液温升",
            "冷却液",
            "油箱容积",
        ),
        inputs=(
            Param(
                "cutting_power",
                "Power that turns into heat at the cut.",
                unit="kW",
                symbol="P_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "coolant_share",
                "Share of this heat that goes into the coolant.",
                unit="percent",
                symbol="q",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "density",
                "Density of the coolant.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=1000.0,
                default_reason="water based",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "heat_capacity",
                "Specific heat of the coolant.",
                unit="J/(kg*K)",
                symbol="c",
                required=False,
                default=4180.0,
                default_reason="water based",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_rise",
                "Rise allowed at the cut, to get the flow.",
                unit="delta_degC",
                symbol="ΔT",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow",
                "Flow, to get the rise.",
                unit="L/min",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pump_power",
                "Power of the pump, which also heats the coolant.",
                unit="kW",
                symbol="P_p",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "tank_volume",
                "Coolant in the machine.",
                unit="L",
                symbol="V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tank_losses",
                "Heat that the tank gives off by itself.",
                unit="kW",
                symbol="P_l",
                required=False,
                default=0.0,
                default_reason="on the safe side",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("flow_result", "Flow.", "L/min", "Q_r"),
            Output("rise", "Rise at the cut.", "delta_degC", "ΔT_r"),
            Output("coolant_heat", "Heat into the coolant at the cut.", "kW", "P_k"),
            Output("cooler_power", "Cooler that keeps the tank even.", "kW", "P_e"),
            Output("tank_rate", "Warming of the tank without a cooler, at first.", "delta_degC/hour", "w"),
            Output("turnover", "Time to pump the tank once.", "min", "t_u"),
        ),
        formulas=(
            "ρ·c·Q·ΔT = q·P_c",
            "P_e = q·P_c + P_p − P_l",
            "w = P_e/(ρ·c·V)",
            "t_u = V/Q",
        ),
        assumptions=("All of the flow takes part in the cooling and mixes.",),
        limitations=(
            "The share of the heat that reaches the coolant is an estimate; chips carry most of it away.",
            "Flushing chips often needs more flow than cooling.",
        ),
        sources=(HEAT_BALANCE,),
        related=(
            "mechanical/Y-1205",
            "mechanical/Y-1302",
            "mechanical/Y-4302",
        ),
        formula=_formula,
    )
)
