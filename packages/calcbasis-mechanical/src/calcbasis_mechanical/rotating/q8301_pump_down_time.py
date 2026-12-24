"""mechanical/Q-8301 — time to pump down a vessel."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import VACUUM, VACUUM_TIME, scope_error

CALC_ID = "mechanical/Q-8301"


def _formula(v, ctx):
    start, end, pump = v["start_pressure"], v["end_pressure"], v["pump_speed"]
    if end >= start:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wanted pressure must be below the pressure at the start.",
            hint="Swap them.",
        )
    line = v["conductance"]
    speed = pump if line is None else pump * (line / (pump + line))
    base = v["ultimate_pressure"] + 3600.0 * v["leak_rate"] / speed
    if end <= base:
        raise scope_error(
            CALC_ID,
            f"the vessel only reaches {base:.4g} Pa.",
            "Find the leak, or use a larger pump or one with a lower final pressure.",
        )
    tau = 60.0 * v["volume"] / speed
    time = tau * math.log((start - base) / (end - base))
    if end < 1.2 * base:
        ctx.warn(
            "near_final", "The wanted pressure lies close to the final one, so the time depends strongly on the leak."
        )
    return {
        "time": time,
        "effective_speed": speed,
        "final_pressure": base,
        "time_constant": tau,
        "time_tight": tau * math.log(start / end),
        "pump_inlet_pressure": v["ultimate_pressure"] + (end - v["ultimate_pressure"]) * speed / pump,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Time to pump down a vessel",
        version="1.0.0",
        summary="Time that a vacuum pump needs to bring a vessel from one pressure to another, with the conductance of the line, a leak and the lowest pressure of the pump, and the pressure that is reached in the end.",
        keywords=(
            "pump-down time",
            "evacuation time",
            "vacuum vessel time",
            "vacuum pump sizing",
            "leak rate final pressure",
            "抽气时间",
            "抽真空时间",
            "真空泵选型",
            "极限压力",
            "漏气率",
        ),
        inputs=(
            Param(
                "volume",
                "Volume of the vessel with its pipes.",
                unit="m**3",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pump_speed",
                "Pumping speed of the pump, constant over the range.",
                unit="m**3/h",
                symbol="S",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "conductance",
                "Conductance of the line at the mean pressure.",
                unit="m**3/h",
                symbol="C",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "start_pressure",
                "Absolute pressure at the start.",
                unit="Pa",
                symbol="p_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_pressure",
                "Absolute pressure wanted.",
                unit="Pa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "leak_rate",
                "Gas that leaks in or leaves the walls.",
                unit="Pa*m**3/s",
                symbol="q_L",
                required=False,
                default=0.0,
                default_reason="tight vessel",
                hard_min=0.0,
            ),
            Param(
                "ultimate_pressure",
                "Lowest pressure of the pump at closed inlet.",
                unit="Pa",
                symbol="p_u",
                required=False,
                default=0.0,
                default_reason="far below the pressures here",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("time", "Time to reach the wanted pressure.", "min", "t"),
            Output("effective_speed", "Pumping speed at the vessel.", "m**3/h", "S_e"),
            Output("final_pressure", "Pressure reached after a long time.", "Pa", "p_b"),
            Output("time_constant", "Time in which the distance to the final pressure falls to 37 %.", "min", "τ"),
            Output("time_tight", "Time without leak and with an ideal pump.", "min", "t_0"),
            Output("pump_inlet_pressure", "Pressure at the pump when the vessel has the wanted pressure.", "Pa", "p_i"),
        ),
        formulas=(
            "1/S_e = 1/S + 1/C",
            "V·dp/dt = −S_e·(p − p_u) + q_L",
            "p_b = p_u + q_L/S_e, τ = V/S_e",
            "t = τ·ln[(p_0 − p_b)/(p_1 − p_b)]",
        ),
        assumptions=(
            "The gas in the vessel keeps its temperature.",
            "Pumping speed and conductance do not change with the pressure; for a curve go in steps.",
        ),
        limitations=(
            "Rough vacuum: below about 10 Pa the gas from the walls and not the volume sets the time.",
            "Water in the vessel holds the pressure at its vapour pressure until it is gone.",
        ),
        sources=(
            VACUUM_TIME,
            VACUUM,
        ),
        related=(
            "mechanical/Q-8303",
            "mechanical/Q-8307",
        ),
        formula=_formula,
    )
)
