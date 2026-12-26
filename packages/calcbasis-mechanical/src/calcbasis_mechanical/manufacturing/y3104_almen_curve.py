"""mechanical/Y-3104 — peening intensity from Almen strips."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import ALMEN_CURVE, NASA_PEEN, scope_error

CALC_ID = "mechanical/Y-3104"


def _formula(v, ctx):
    rows = v["strips"]
    times, heights = [r["time"] for r in rows], [r["arc_height"] for r in rows]
    if len(set(times)) < 3:
        raise scope_error(CALC_ID, "the strips cover fewer than three exposure times.", "Add other times.")

    def level(rate):
        """Best final height for a rate, and the sum of the squared deviations."""
        shape = [-math.expm1(-rate * t) for t in times]
        height = sum(a * b for a, b in zip(shape, heights, strict=True)) / sum(a * a for a in shape)
        return height, sum((height * a - b) ** 2 for a, b in zip(shape, heights, strict=True))

    low, high = math.log(1e-2 / max(times)), math.log(50.0 / min(times))
    grid = [low + (high - low) * i / 400.0 for i in range(401)]
    best = min(range(401), key=lambda i: level(math.exp(grid[i]))[1])
    if best in (0, 400):
        raise scope_error(
            CALC_ID, "the arc heights do not bend towards a limit.", "Use shorter and longer exposures around the knee."
        )
    a, b = grid[best - 1], grid[best + 1]
    golden = (math.sqrt(5.0) - 1.0) / 2.0
    for _ in range(80):
        c, d = b - golden * (b - a), a + golden * (b - a)
        if level(math.exp(c))[1] < level(math.exp(d))[1]:
            b = d
        else:
            a = c
    rate = math.exp((a + b) / 2.0)
    final, squares = level(rate)
    saturation, intensity = math.log(10.0) / rate, 0.9 * final
    if max(times) < 2.0 * saturation * (1.0 - 1e-6):
        ctx.warn("curve_too_short", "No strip was exposed for twice the saturation time: add a longer exposure.")
    least, most = v["least_intensity"], v["largest_intensity"]
    if (least is not None and intensity < least) or (most is not None and intensity > most):
        ctx.warn(
            "intensity_out_of_range", "The intensity lies outside the range wanted: change pressure, speed or shot."
        )
    return {
        "intensity": intensity,
        "saturation_time": saturation,
        "final_height": final,
        "fit_error": 1000.0 * math.sqrt(squares / len(rows)),
        "time_covered": max(times) / saturation,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Peening intensity from Almen strips",
        version="1.0.0",
        summary="Saturation time and peening intensity from the arc heights of Almen strips: a rising curve is fitted and the point is found where twice the time adds ten per cent, with a check against the range wanted.",
        keywords=(
            "Almen strip",
            "peening intensity",
            "saturation curve",
            "arc height",
            "喷丸强度",
            "Almen 试片",
            "饱和曲线",
            "弧高",
        ),
        inputs=(
            Param(
                "strips",
                "Exposure times and arc heights, one row per strip.",
                kind="table",
                fields=(
                    Param(
                        "time",
                        "Exposure time or number of passes in minutes.",
                        unit="min",
                        symbol="t",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "arc_height",
                        "Arc height of the strip.",
                        unit="mm",
                        symbol="h",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=4,
                max_rows=50,
            ),
            Param(
                "least_intensity",
                "Lower limit of the intensity wanted.",
                unit="mm",
                symbol="I_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "largest_intensity",
                "Upper limit of the intensity wanted.",
                unit="mm",
                symbol="I_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("intensity", "Arc height at saturation.", "mm", "I_s"),
            Output("saturation_time", "Exposure time at saturation.", "min", "t_s"),
            Output("final_height", "Arc height that the curve tends to.", "mm", "h_e"),
            Output("fit_error", "Root mean square deviation of the strips from the curve.", "um", "e_r"),
            Output("time_covered", "Longest exposure over the saturation time.", "1", "q"),
        ),
        formulas=(
            "h = h_e·(1 − exp(−b·t))",
            "h(2·t_s) = 1.1·h(t_s), so t_s = ln(10)/b",
            "I_s = 0.9·h_e",
        ),
        assumptions=(
            "The arc height rises as one exponential curve to a final value.",
            "All strips are of the same kind (N, A or C) and were measured on the same gauge.",
        ),
        limitations=(
            "Other curves with one more constant fit some data better and move the result by a few per cent.",
            "The intensity holds for the strip, not for the part: hardness and thickness of the part change the depth of the layer.",
        ),
        sources=(
            NASA_PEEN,
            ALMEN_CURVE,
        ),
        related=(
            "mechanical/Y-3103",
            "mechanical/Y-8207",
        ),
        formula=_formula,
    )
)
