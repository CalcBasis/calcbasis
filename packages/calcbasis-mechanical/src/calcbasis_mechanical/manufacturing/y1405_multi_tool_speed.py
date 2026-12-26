"""mechanical/Y-1405 — best spindle speed for several tools at once."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..machine._strength import bisect
from ._common import NPTEL_LIFE, OPTIMUM, surface_speed

CALC_ID = "mechanical/Y-1405"


def _formula(v, ctx):
    rows = []
    for tool in v["tools"]:
        n = tool["taylor_exponent"]
        lost = tool["change_time"] + tool["edge_cost"] / v["machine_rate"]
        rpm_one = 1000.0 * tool["taylor_constant"] / (math.pi * tool["diameter"])  # life of one minute
        rows.append((n, math.log(tool["cut_share"] * lost), math.log(rpm_one)))

    def shares(x):
        return [math.exp(min(600.0, w + (x - one) / n)) for n, w, one in rows]

    # each tool alone gives an upper limit; with all of them the best speed is lower
    alone = [one - n * (w + math.log(1.0 / n - 1.0)) for n, w, one in rows]
    high = min(alone)
    low = high - max(n for n, _, _ in rows) * math.log(len(rows)) - 1e-9
    log_best = bisect(
        lambda x: sum(s * (1.0 / r[0] - 1.0) for s, r in zip(shares(x), rows, strict=True)) - 1.0, low, high + 1e-9
    )
    best, used = math.exp(log_best), shares(log_best)
    worst = used.index(max(used))
    n, _, one = rows[worst]
    out = {
        "best_speed": best,
        "lost_share": 100.0 * sum(used),
        "limiting_tool": worst + 1,
        "limiting_life": math.exp((one - log_best) / n),
        "limiting_cut_speed": surface_speed(best, v["tools"][worst]["diameter"]),
    }
    if v["spindle_speed"] is not None:
        other = 1.0 + sum(shares(math.log(v["spindle_speed"])))
        out["extra"] = 100.0 * (other * best / v["spindle_speed"] / (1.0 + sum(used)) - 1.0)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Best spindle speed for several tools at once",
        version="1.0.0",
        summary="Spindle speed with the lowest cost or the shortest time when several tools cut at the same spindle speed, from the Taylor equation of each tool, with the tool that limits the speed.",
        keywords=(
            "multi-tool turning",
            "multi spindle",
            "optimum spindle speed",
            "several tools",
            "Taylor equation",
            "多刀加工",
            "最优转速",
            "组合刀具",
            "泰勒公式",
        ),
        inputs=(
            Param(
                "tools",
                "Tools that cut in the same pass.",
                kind="table",
                fields=(
                    Param(
                        "diameter",
                        "Diameter that the tool cuts.",
                        unit="mm",
                        symbol="d_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "taylor_exponent",
                        "Exponent of the Taylor equation.",
                        symbol="n_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                        hard_max=0.99,
                    ),
                    Param(
                        "taylor_constant",
                        "Constant of the Taylor equation.",
                        unit="m/min",
                        symbol="C_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "cut_share",
                        "Share of the pass in which it cuts.",
                        symbol="λ_i",
                        required=False,
                        default=1.0,
                        default_reason="cuts all the time",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                        hard_max=1.0,
                    ),
                    Param(
                        "change_time",
                        "Time to change its edge.",
                        unit="min",
                        symbol="t_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "edge_cost",
                        "Cost of its edge; leave it out for the shortest time.",
                        symbol="K_i",
                        required=False,
                        default=0.0,
                        default_reason="shortest time",
                        hard_min=0.0,
                    ),
                ),
                min_rows=1,
                max_rows=20,
            ),
            Param(
                "machine_rate",
                "Cost of machine and operator per minute.",
                symbol="K_m",
                required=False,
                default=1.0,
                default_reason="edge costs given in minutes of machine time",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "spindle_speed",
                "A spindle speed to compare.",
                unit="rpm",
                symbol="N",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("best_speed", "Best spindle speed.", "rpm", "N_0"),
            Output("lost_share", "Time or cost of the edges over that of the cut.", "percent", "q_0"),
            Output("limiting_tool", "Number of the tool with the largest share of it.", "1", "i_m"),
            Output("limiting_life", "Life of the edge of this tool, in the cut.", "min", "T_m"),
            Output("limiting_cut_speed", "Cutting speed of this tool.", "m/min", "v_m"),
            Output("extra", "Extra cost or time at the speed to compare.", "percent", "x"),
        ),
        formulas=(
            "v_i = π·d_i·N, T_i = (C_i/v_i)^(1/n_i)",
            "k(N) = (1 + Σ λ_i·W_i/T_i)/N, W_i = t_i + K_i/K_m",
            "Σ λ_i·W_i/T_i·(1/n_i − 1) = 1 at N_0",
        ),
        assumptions=(
            "All tools share one spindle speed and their feeds per turn stay the same.",
            "Each edge is changed when it is worn, by itself.",
        ),
        limitations=(
            "Changing all edges together at a fixed interval needs another plan.",
            "The equations hold only in the range of speeds of their tests.",
        ),
        sources=(
            OPTIMUM,
            NPTEL_LIFE,
        ),
        related=(
            "mechanical/Y-1401",
            "mechanical/Y-1403",
            "mechanical/Y-1308",
        ),
        formula=_formula,
    )
)
