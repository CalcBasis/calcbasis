"""mechanical/N-7104 — balance of parallel loops."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50736_WATER, scope_error

CALC_ID = "mechanical/N-7104"


def _formula(v, ctx):
    losses = [loop["pressure_loss"] for loop in v["loops"]]
    if len(losses) < 2:
        raise scope_error(CALC_ID, "one loop has nothing to compare with.", "Give at least two parallel loops.")
    largest, smallest, limit = max(losses), min(losses), v["limit"]
    difference = 100.0 * (1.0 - smallest / largest)
    if difference > limit * (1.0 + 1e-9):
        ctx.warn("not_balanced", "The difference is above the limit. Change pipe sizes or add balancing valves.")
    return {
        "imbalance": difference,
        "utilization": difference / limit,
        "largest_loss": largest,
        "smallest_loss": smallest,
        "excess": largest - smallest,
        "flow_error": 100.0 * (math.sqrt(largest / smallest) - 1.0),
        "loops_beyond": sum(100.0 * (1.0 - x / largest) > limit * (1.0 + 1e-9) for x in losses),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Balance of parallel water loops: difference of their pressure losses",
        version="1.0.0",
        summary=(
            "Largest relative difference between the pressure losses of parallel loops of a heating or air "
            "conditioning water system, checked against 15 %, and the pressure that balancing valves have to "
            "take."
        ),
        keywords=(
            "hydraulic balance",
            "parallel loops",
            "pressure loss difference",
            "balancing",
            "15 percent rule",
            "loop imbalance",
            "水力平衡",
            "并联环路",
            "不平衡率",
            "压力损失相对差额",
            "水力失调",
        ),
        inputs=(
            Param(
                "loops",
                "Parallel loops, without their common pipes.",
                kind="table",
                min_rows=1,
                max_rows=60,
                fields=(
                    Param(
                        "pressure_loss",
                        "Pressure loss of the loop at design flow.",
                        unit="kPa",
                        symbol="ΔP_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            Param(
                "limit",
                "Largest difference allowed.",
                unit="percent",
                symbol="x_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
                default=15.0,
                default_reason="clauses 5.9.11 and 8.5.14 of GB 50736",
            ),
        ),
        outputs=(
            Output("imbalance", "Largest relative difference.", "percent", "x_m"),
            Output("utilization", "Difference over the limit.", "1", "u"),
            Output("largest_loss", "Pressure loss of the index loop.", "kPa", "ΔP_max"),
            Output("smallest_loss", "Smallest pressure loss.", "kPa", "ΔP_min"),
            Output("excess", "Pressure that a valve has to take in the loop with the smallest loss.", "kPa", "ΔP_x"),
            Output("flow_error", "Extra flow of that loop without a valve.", "percent", "x_G"),
            Output("loops_beyond", "Loops beyond the limit.", "1", "n_x"),
        ),
        formulas=(
            "ΔP_max = max(ΔP_i), ΔP_min = min(ΔP_i)",
            "x_m = 100·(ΔP_max − ΔP_min)/ΔP_max",
            "ΔP_x = ΔP_max − ΔP_min",
            "x_G = 100·(√(ΔP_max/ΔP_min) − 1)",
            "n_x: loops with 100·(1 − ΔP_i/ΔP_max) > x_a",
            "u = x_m/x_a",
        ),
        assumptions=(
            "The loops start and end at the same two points.",
            "The loss grows with the square of the flow.",
        ),
        limitations=(
            "Pipes that all loops share do not count.",
            (
                "In heating systems of several storeys add the gravity head of mechanical/N-7103 to the drive of the "
                "upper loops."
            ),
            "First change pipe sizes; a valve takes only what is left.",
        ),
        sources=(GB_50736_WATER,),
        related=(
            "mechanical/N-7103",
            "mechanical/N-7106",
            "mechanical/N-7107",
        ),
        formula=_formula,
    )
)
