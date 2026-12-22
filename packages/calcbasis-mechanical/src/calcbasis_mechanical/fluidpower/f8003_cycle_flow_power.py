"""mechanical/F-8003 — pump flow and motor power over a work cycle."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS, efficiency, pressure

CALC_ID = "mechanical/F-8003"


def _formula(v, ctx):
    steps = v["phases"]
    cycle = sum(s["duration"] for s in steps)
    volume = sum(s["duration"] * s["flow"] for s in steps) / 60.0
    if volume <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: no phase of the cycle uses oil. No result is returned.",
            hint="Give the flow of at least one phase.",
        )
    share = 1.0 + v["flow_reserve"]
    powers = [s["pressure"] * s["flow"] * share / 600.0 / v["pump_efficiency"] for s in steps]
    peak = max(s["flow"] for s in steps) * share
    mean = 60.0 * volume / cycle * share
    return {
        "pump_flow": peak,
        "peak_power": max(powers),
        "rms_power": math.sqrt(sum(p**2 * s["duration"] for p, s in zip(powers, steps, strict=True)) / cycle),
        "mean_power": sum(p * s["duration"] for p, s in zip(powers, steps, strict=True)) / cycle,
        "mean_flow": mean,
        "cycle_time": cycle,
        "oil_per_cycle": volume,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pump flow and motor power over a hydraulic work cycle",
        version="1.0.0",
        summary=(
            "Largest and mean flow, and peak, mean and root-mean-square shaft power, of a hydraulic cycle given as a "
            "table of phases with duration, flow and pressure. The largest flow sizes the pump, the root mean square "
            "the electric motor, and the mean flow tells whether an accumulator would pay."
        ),
        keywords=(
            "work cycle",
            "duty cycle",
            "pump flow requirement",
            "RMS power",
            "motor size",
            "peak power",
            "mean flow",
            "工作循环",
            "泵流量确定",
            "等效功率",
            "均方根功率",
            "循环时间",
        ),
        inputs=(
            Param(
                "phases",
                "Phases of the cycle in order. Add up the flows of actuators that move together. A pause has flow 0.",
                kind="table",
                fields=(
                    Param(
                        "duration",
                        "Duration of the phase.",
                        unit="s",
                        symbol="t_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("flow", "Flow used in the phase.", unit="L/min", symbol="Q_i", hard_min=0.0),
                    pressure("pressure", "Pressure at the pump in the phase.", "p_i"),
                ),
                min_rows=1,
                max_rows=30,
            ),
            Param(
                "flow_reserve",
                "Share added to every flow for leakage, for example 0.1.",
                symbol="x_l",
                required=False,
                default=0.0,
                default_reason="no reserve asked for",
                hard_min=0.0,
                hard_max=1.0,
            ),
            efficiency("pump_efficiency", "Overall efficiency of the pump.", "η"),
        ),
        outputs=(
            Output("pump_flow", "Flow the pump must deliver in the busiest phase.", "L/min", "Q_p"),
            Output("peak_power", "Largest shaft power.", "kW", "P_max"),
            Output("rms_power", "Root mean square of the shaft power.", "kW", "P_rms"),
            Output("mean_power", "Mean shaft power.", "kW", "P_m"),
            Output("mean_flow", "Mean flow with the reserve.", "L/min", "Q_m"),
            Output("cycle_time", "Duration of the cycle.", "s", "t_c"),
            Output("oil_per_cycle", "Oil used in one cycle without the reserve.", "L", "V_z"),
        ),
        formulas=(
            "Q_p = (1 + x_l)·max(Q_i)",
            "P_i = (1 + x_l)·p_i·Q_i/η, P_max = max(P_i)",
            "P_rms = √(ΣP_i²·t_i/t_c)",
            "P_m = ΣP_i·t_i/t_c",
            "Q_m = (1 + x_l)·ΣQ_i·t_i/t_c",
            "t_c = Σt_i, V_z = ΣQ_i·t_i",
        ),
        assumptions=("The pump delivers only what a phase needs (load sensing or variable speed), at one efficiency.",),
        limitations=(
            "A fixed pump that sends the rest over the relief valve takes more power; give its full flow and the "
            "relief pressure for every phase then.",
            "The motor must also be able to give the peak torque and must suit the length of the cycle.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/F-2005", "mechanical/F-1003", "mechanical/F-6101"),
        formula=_formula,
    )
)
