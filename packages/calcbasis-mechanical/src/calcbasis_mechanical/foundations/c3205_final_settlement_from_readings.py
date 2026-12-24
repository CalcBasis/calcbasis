"""mechanical/C-3205 — Final settlement from settlement readings (hyperbolic and Asaoka method)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import positive, statics

CALC_ID = "mechanical/C-3205"
SCOPE = "Fits a curve to measured settlements under a constant load."


def line(xs: list[float], ys: list[float]) -> tuple[float, float, float]:
    """Slope, start value and squared correlation of the best straight line."""
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True))
    syy = sum((y - my) ** 2 for y in ys)
    slope = sxy / sxx if sxx > 0.0 else 0.0
    return slope, my - slope * mx, sxy**2 / (sxx * syy) if sxx * syy > 0.0 else 1.0


def _formula(v, ctx):
    rows = v["readings"]
    times, sizes = [r["time"] for r in rows], [r["settlement"] for r in rows]
    if any(b <= a for a, b in zip(times, times[1:], strict=False)):
        raise CalcError("invalid_value", f"{CALC_ID}: the times must grow from row to row.", hint="Sort the readings.")
    if any(b <= a for a, b in zip(sizes, sizes[1:], strict=False)):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the settlement must grow from row to row.",
            hint="Smooth the readings first and leave out readings before the full load.",
        )
    start, begin = times[0], sizes[0]
    later = v["later_time"]
    if later is not None and later < times[-1]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: later_time lies before the last reading.",
            hint="It counts from the same start as the readings.",
        )
    result = {}
    if v["method"] == "hyperbolic":
        spans = [t - start for t in times[1:]]
        ratios = [d / (s - begin) for d, s in zip(spans, sizes[1:], strict=True)]
        slope, base, fit = line(spans, ratios)
        if slope <= 0.0 or base < 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the readings do not bend like a hyperbola yet.",
                hint="Take more readings, or start at a later reading.",
            )
        final = begin + 1.0 / slope
        ahead = None if later is None else begin + (later - start) / (base + slope * (later - start))
    else:
        step = times[1] - times[0]
        if any(abs(b - a - step) > 1e-6 * step for a, b in zip(times, times[1:], strict=False)):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: Asaoka's method needs readings at equal steps of time.",
                hint="Read the values off a smooth curve at equal steps.",
            )
        slope, base, fit = line(sizes[:-1], sizes[1:])
        if not 0.0 < slope < 1.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the settlement does not slow down yet, so no final value can be found.",
                hint="Take more readings, or start at a later reading.",
            )
        final = base / (1.0 - slope)
        ahead = None if later is None else final - (final - sizes[-1]) * slope ** ((later - times[-1]) / step)
        result["slope"] = slope
        if v["drainage_path"] is not None:
            result["consolidation_coefficient"] = (
                -4.0 * v["drainage_path"] ** 2 * math.log(slope) * 365.25 / (math.pi**2 * step)
            )
    if final < sizes[-1]:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the final settlement comes out below the last reading.",
            hint="The readings do not follow the method. Check them.",
        )
    degree = 100.0 * sizes[-1] / final
    result |= {
        "final_settlement": final,
        "consolidation_degree": degree,
        "rest_settlement": final - sizes[-1],
        "fit": fit,
    }
    if ahead is not None:
        result["later_settlement"] = ahead
        result["settlement_after"] = final - ahead
    if degree < 60.0 * (1.0 - 1e-9):
        ctx.warn(
            "early_readings",
            f"Only {degree:.3g} % of the final settlement has come. A forecast this early is not reliable.",
        )
    if fit < 0.95:
        ctx.warn("poor_fit", f"The readings scatter around the line. The squared correlation is {fit:.3g}.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Final settlement from settlement readings (hyperbolic and Asaoka method)",
        version="1.0.0",
        summary="Final settlement, degree of consolidation and later settlement from measured settlements under a constant load, by the hyperbolic method or by Asaoka's method for readings at equal times.",
        keywords=(
            "沉降观测数据推算",
            "根据沉降观测推算还会沉多少",
            "how far will my building still sink",
            "final settlement",
            "settlement readings",
            "settlement prediction",
            "hyperbolic method",
            "Asaoka",
            "three point method",
            "preloading",
            "degree of consolidation",
            "monitoring",
            "最终沉降推算",
            "实测沉降",
            "双曲线法",
            "浅冈法",
            "三点法",
            "预压卸载",
            "固结度",
            "工后沉降",
        ),
        inputs=(
            Param(
                "method",
                "hyperbolic for readings at any times, asaoka for readings at equal steps.",
                kind="choice",
                choices=("hyperbolic", "asaoka"),
                default="hyperbolic",
                default_reason="gives the larger final settlement of the two, on the safe side",
            ),
            Param(
                "readings",
                "Measured settlements after the full load is on, in the order of time.",
                kind="table",
                min_rows=3,
                max_rows=200,
                fields=(
                    Param("time", "Time from any fixed start.", unit="day", symbol="t_i", hard_min=0.0),
                    Param("settlement", "Measured settlement.", unit="mm", symbol="s_i", hard_min=0.0),
                ),
            ),
            positive("later_time", "Time at which you want the settlement, from the same start.", "day", "t_l", False),
            positive(
                "drainage_path",
                "Longest way of the water out of the clay, for the consolidation coefficient by asaoka.",
                "m",
                "H_d",
                False,
            ),
        ),
        outputs=(
            Output("final_settlement", "Final settlement under this load.", "mm", "s_f"),
            Output("consolidation_degree", "Last reading over the final settlement.", "percent", "U"),
            Output("rest_settlement", "Settlement still to come after the last reading.", "mm", "s_r"),
            Output("later_settlement", "Settlement at later_time.", "mm", "s_l"),
            Output("settlement_after", "Settlement still to come after later_time.", "mm", "s_a"),
            Output("fit", "Squared correlation of the straight line. 1 is a perfect fit.", "1", "R²"),
            Output("slope", "Slope of Asaoka's line.", "1", "β_1"),
            Output(
                "consolidation_coefficient", "Vertical consolidation coefficient from the slope.", "m**2/year", "c_v"
            ),
        ),
        formulas=(
            "(t − t_0)/(s − s_0) = a + b·(t − t_0) (hyperbolic)",
            "s_f = s_0 + 1/b",
            "s_n = β_0 + β_1·s_{n−1} (asaoka)",
            "s_f = β_0/(1 − β_1)",
            "c_v = −4·H_d²·ln(β_1)/(π²·Δt)",
            "U = s_last/s_f",
        ),
        assumptions=(
            "The load stays the same from the first reading on.",
            "The method of Asaoka comes from the first term of Terzaghi's series: the rest of the settlement falls by the same share in every step.",
            "With three readings at equal steps, Asaoka's method is the three point method.",
        ),
        limitations=(
            SCOPE,
            "The forecast needs readings well after the end of loading. Many rules ask for more than 60 % of the final settlement.",
            "Slow creep of soft clay and peat after consolidation is not in the result (C-3107).",
            "A new load, a change of the ground water or a repair of the survey points spoils the fit.",
        ),
        sources=(statics,),
        related=(
            "mechanical/C-3201",
            "mechanical/C-3203",
            "mechanical/C-3204",
            "mechanical/C-3107",
        ),
        formula=_formula,
    )
)
