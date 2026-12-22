"""mechanical/F-4402 — flow of a four-way servo valve under load."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS, pressure
from ._throttle import MOOG_VALVES, NPTEL_SERVO, rated_drop, rated_flow

CALC_ID = "mechanical/F-4402"


def _formula(v, ctx):
    supply = v["supply_pressure"] - v["return_pressure"]
    load = v["load_pressure"]
    if supply <= 0.0 or load >= supply:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: no pressure is left for the valve; the drive stands still or runs back. No result is returned.",
            hint="The load pressure must stay below the supply pressure less the return pressure.",
        )
    if load < -supply:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the load pulls so hard that one side of the drive runs empty. No result is returned.",
            hint="A pulling load may not exceed the supply pressure times the area.",
        )
    drop = supply - load
    unit_flow = v["opening"] * v["rated_flow"] / math.sqrt(v["rated_pressure_drop"])
    flow = unit_flow * math.sqrt(drop)
    best = 2.0 * supply / 3.0
    if load > best * (1.0 + 1e-9):
        ctx.warn(
            "load_pressure_high",
            f"The load takes {load / supply:.0%} of the pressure. Above two thirds the power at the load falls again "
            "and little pressure is left to steer the drive.",
        )
    return {
        "load_flow": flow,
        "no_load_flow": unit_flow * math.sqrt(supply),
        "valve_pressure_drop": drop,
        "load_power": load * flow / 600.0,
        "best_load_pressure": best,
        "greatest_power": best * unit_flow * math.sqrt(supply / 3.0) / 600.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Servo valve flow under load",
        version="1.0.0",
        summary=(
            "Flow of a four-way servo or proportional valve with zero lap at a load pressure and an opening, from its "
            "rated flow: Q_L = y·Q_N·√((p_s − p_t − p_L)/Δp_N). Also the flow without load, the power at the load and "
            "the load pressure of two thirds of the supply at which that power is greatest."
        ),
        keywords=(
            "servo valve",
            "servovalve flow",
            "proportional valve flow",
            "load flow",
            "load pressure",
            "no-load flow",
            "maximum power transfer",
            "four-way spool valve",
            "伺服阀流量",
            "负载流量",
            "负载压力",
            "四通滑阀",
            "比例阀流量",
            "空载流量",
            "最大功率",
        ),
        inputs=(
            rated_flow("Rated flow of the valve at full opening."),
            rated_drop(
                "Pressure drop of the rated flow over both edges together: often 70 bar for servo valves and 10 bar "
                "for proportional valves. Double a value given for one edge."
            ),
            pressure("supply_pressure", "Pressure at port P of the valve.", "p_s"),
            Param(
                "load_pressure",
                "Load pressure: difference of the pressures at the ports A and B. Negative for a load that pulls.",
                unit="bar",
                symbol="p_L",
            ),
            Param(
                "opening",
                "Opening of the valve as a share of the full stroke or signal.",
                symbol="y",
                required=False,
                default=1.0,
                default_reason="valve fully open",
                hard_min=0.0,
                hard_max=1.0,
            ),
            pressure(
                "return_pressure",
                "Pressure at port T.",
                "p_t",
                required=False,
                default=0.0,
                default_reason="return line without resistance",
            ),
        ),
        outputs=(
            Output("load_flow", "Flow to the drive.", "L/min", "Q_L"),
            Output("no_load_flow", "Flow at the same opening without load.", "L/min", "Q_0"),
            Output("valve_pressure_drop", "Pressure drop over both edges.", "bar", "Δp_v"),
            Output("load_power", "Power that reaches the load.", "kW", "P_L"),
            Output("best_load_pressure", "Load pressure with the greatest power at the load.", "bar", "p_L,opt"),
            Output("greatest_power", "Power at that load pressure.", "kW", "P_max"),
        ),
        formulas=(
            "Δp_v = p_s − p_t − p_L",
            "Q_L = y·Q_N·√(Δp_v/Δp_N)",
            "Q_0 = y·Q_N·√((p_s − p_t)/Δp_N)",
            "P_L = p_L·Q_L",
            "p_L,opt = 2/3·(p_s − p_t), from dP_L/dp_L = 0",
        ),
        assumptions=(
            "Equal edges, zero lap and equal flows at A and B: an equal-area cylinder or a motor.",
            "The flow grows in proportion to the opening.",
        ),
        limitations=(
            "With a single-rod cylinder the two edges carry different flows and the pressures jump at reversal; the "
            "result is then only a first estimate.",
            "Leakage in the middle position and the dynamics of the valve are not described.",
        ),
        sources=(MECHANICS, NPTEL_SERVO, MOOG_VALVES),
        related=("mechanical/F-4403", "mechanical/F-4002", "mechanical/F-8301"),
        formula=_formula,
    )
)
