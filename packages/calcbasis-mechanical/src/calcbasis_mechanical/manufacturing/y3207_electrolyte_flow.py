"""mechanical/Y-3207 — electrolyte flow and temperature in ECM."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import HEAT_BALANCE, one_of, scope_error

CALC_ID = "mechanical/Y-3207"


def _formula(v, ctx):
    if v["overvoltage"] >= v["voltage"]:
        raise scope_error(CALC_ID, "no voltage is left for the liquid.", "Check both voltages.")
    room = v["boiling_temperature"] - v["inlet_temperature"]
    if room <= 0.0:
        raise scope_error(CALC_ID, "the electrolyte boils at the inlet.", "Check the temperatures.")
    heat = (v["voltage"] - v["overvoltage"]) * v["current"] / 1000.0
    store = v["density"] * v["heat_capacity"] / 1e6
    if one_of(CALC_ID, v, ("allowed_rise", "flow")) == "flow":
        flow, rise = v["flow"], 60.0 * heat / (store * v["flow"])
    else:
        flow, rise = 60.0 * heat / (store * v["allowed_rise"]), v["allowed_rise"]
    if rise >= room:
        raise scope_error(CALC_ID, "the electrolyte boils before it leaves the gap.", "Raise the flow.")
    out = {
        "flow_result": flow,
        "rise": rise,
        "outlet_temperature": v["inlet_temperature"] + rise,
        "heat": heat,
        "boiling_flow": 60.0 * heat / (store * room),
    }
    if v["gap"] is not None and v["flow_width"] is not None:
        out["gap_speed"] = 1000.0 * flow / (60.0 * v["gap"] * v["flow_width"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Electrolyte flow and temperature in ECM",
        version="1.0.0",
        summary="Electrolyte flow for an allowed warming in electrochemical machining, or the warming for a flow, from current and voltage, with the speed in the gap and the distance to boiling.",
        keywords=(
            "electrochemical machining",
            "ECM",
            "electrolyte flow",
            "temperature rise",
            "gap velocity",
            "电解加工",
            "电解液流量",
            "温升",
            "间隙流速",
        ),
        inputs=(
            Param("current", "Current.", unit="A", symbol="I", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "voltage",
                "Voltage between the electrodes.",
                unit="V",
                symbol="U",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "overvoltage",
                "Part of the voltage lost at the electrodes, outside the liquid.",
                unit="V",
                symbol="U_v",
                required=False,
                default=0.0,
                default_reason="all heat goes into the liquid",
                hard_min=0.0,
            ),
            Param(
                "density",
                "Density of the electrolyte.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "heat_capacity",
                "Specific heat of the electrolyte.",
                unit="J/(kg*K)",
                symbol="c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_temperature",
                "Temperature at the inlet.",
                unit="degC",
                symbol="T_1",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "boiling_temperature",
                "Boiling point at the pressure at the outlet.",
                unit="degC",
                symbol="T_b",
                required=False,
                default=100.0,
                default_reason="water at normal pressure",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_rise",
                "Rise allowed, to get the flow.",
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
                "gap",
                "Gap between tool and work.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow_width",
                "Width of the gap across the flow.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("flow_result", "Flow.", "L/min", "Q_r"),
            Output("rise", "Rise.", "delta_degC", "ΔT_r"),
            Output("outlet_temperature", "Temperature at the outlet.", "degC", "T_2"),
            Output("heat", "Heat into the electrolyte.", "kW", "P"),
            Output("boiling_flow", "Flow at which the outlet boils.", "L/min", "Q_b"),
            Output("gap_speed", "Speed in the gap.", "m/s", "w"),
        ),
        formulas=(
            "P = (U − U_v)·I",
            "ρ·c·Q·ΔT = P",
            "Q_b = P/(ρ·c·(T_b − T_1))",
            "w = Q/(s·b)",
        ),
        assumptions=("All of the heat stays in the electrolyte, which mixes across the gap.",),
        limitations=(
            "Gas bubbles take up part of the gap and raise the speed.",
            "A warmer electrolyte conducts better, so the gap grows along the flow; this is not included.",
        ),
        sources=(HEAT_BALANCE,),
        related=(
            "mechanical/Y-3205",
            "mechanical/Y-1309",
        ),
        formula=_formula,
    )
)
