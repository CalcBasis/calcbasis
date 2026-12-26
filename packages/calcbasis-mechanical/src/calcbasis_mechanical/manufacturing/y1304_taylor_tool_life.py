"""mechanical/Y-1304 — taylor's tool life equation from tests."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_LIFE, scope_error

CALC_ID = "mechanical/Y-1304"


def _formula(v, ctx):
    x = [math.log(row["tool_life"]) for row in v["tests"]]
    y = [math.log(row["cutting_speed"]) for row in v["tests"]]
    xm, ym = sum(x) / len(x), sum(y) / len(y)
    spread = sum((a - xm) ** 2 for a in x)
    slope = -sum((a - xm) * (b - ym) for a, b in zip(x, y, strict=True)) / spread if spread > 1e-18 else 0.0
    if slope <= 1e-9:
        raise scope_error(
            CALC_ID,
            "the tests do not show a life that falls with the cutting speed.",
            "Use tests at clearly different speeds, all run to the same wear.",
        )
    log_c = ym + slope * xm
    if slope >= 1.0:
        ctx.warn("unusual_exponent", "An exponent of 1 or more is not usual for a cutting tool; check the tests.")
    out = {
        "exponent": slope,
        "speed_for_one_minute": math.exp(log_c),
        "largest_deviation": max(abs(math.exp(a - (log_c - b) / slope) - 1.0) for a, b in zip(x, y, strict=True)),
    }
    speeds = [row["cutting_speed"] for row in v["tests"]]
    wanted = []
    if v["cutting_speed"] is not None:
        out["tool_life"] = math.exp((log_c - math.log(v["cutting_speed"])) / slope)
        wanted.append(v["cutting_speed"])
    if v["wanted_life"] is not None:
        out["speed_for_life"] = math.exp(log_c - slope * math.log(v["wanted_life"]))
        wanted.append(out["speed_for_life"])
    if any(not 0.7 * min(speeds) <= s <= 1.4 * max(speeds) for s in wanted):
        ctx.warn("far_from_tests", "The speed lies well outside the tests; the straight line may not hold there.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Taylor's tool life equation from tests",
        version="1.0.0",
        summary="Exponent and constant of Taylor's tool life equation from two or more tests, the tool life at another cutting speed and the cutting speed for a wanted life.",
        keywords=(
            "Taylor tool life",
            "tool life equation",
            "VT^n = C",
            "tool wear",
            "刀具寿命",
            "刀具耐用度",
            "泰勒公式",
            "寿命指数",
        ),
        inputs=(
            Param(
                "tests",
                "Tests with the same tool, feed and depth, each run to the same wear.",
                kind="table",
                fields=(
                    Param(
                        "cutting_speed",
                        "Cutting speed of the test.",
                        unit="m/min",
                        symbol="v_c",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("tool_life", "Tool life in the test.", unit="min", hard_min=0.0, hard_min_exclusive=True),
                ),
                min_rows=2,
                max_rows=50,
            ),
            Param(
                "cutting_speed",
                "Cutting speed at which the life is wanted.",
                unit="m/min",
                symbol="v_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_life",
                "Tool life for which the speed is wanted.",
                unit="min",
                symbol="T_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("exponent", "Exponent n.", "1", "n"),
            Output("speed_for_one_minute", "Constant C: the cutting speed for a life of one minute.", "m/min", "C"),
            Output("tool_life", "Tool life at the cutting speed given.", "min", "T"),
            Output("speed_for_life", "Cutting speed for the wanted life.", "m/min", "v_w"),
            Output("largest_deviation", "Largest deviation of a test from the fitted life, as a share.", "1", "d_max"),
        ),
        formulas=(
            "v_c·T^n = C",
            "n = −Σ(x − x_m)·(y − y_m)/Σ(x − x_m)², x = ln T, y = ln v_c",
            "T = (C/v_c)^(1/n), v_w = C/T_w^n",
        ),
        assumptions=(
            "Life and speed lie on a straight line in a diagram with logarithmic scales.",
            "With more than two tests the line is fitted to the speeds by least squares.",
        ),
        limitations=(
            "Holds only for the same tool, material, feed, depth, coolant and wear limit as the tests.",
            "At low speeds a built-up edge shortens the life and the law fails.",
        ),
        sources=(NPTEL_LIFE,),
        related=(
            "mechanical/Y-1305",
            "mechanical/Y-1401",
            "mechanical/Y-1404",
        ),
        formula=_formula,
    )
)
