"""mechanical/X-2202 — simple batch still integrated over measured equilibrium data."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import bisect, fraction, inner_fraction, one_of, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-2202"


RAYLEIGH = own(
    "Balance of a simple still", "Derived from d(W·x) = y·dW and integrated exactly for straight pieces of the curve."
)
NPTEL = Source(
    title="Mass Transfer Operation 1, module 5, lecture 2: batch distillation, equation 5.9 and example 5.1",
    publisher="NPTEL, Indian Institutes of Technology",
    license_status="method_cited",
    url="https://archive.nptel.ac.in/content/storage2/courses/103103035/module5/lec2.pdf",
    note="The equation and the example with isopropanol and water were read there.",
)


def _formula(v, ctx):
    points = [(row["liquid"], row["vapor"]) for row in v["equilibrium"]]
    if points[0][0] > 0.0:
        points.insert(0, (0.0, 0.0))
    if any(two[0] <= one[0] for one, two in zip(points, points[1:], strict=False)):
        raise value_error(CALC_ID, "the liquid fractions must rise from row to row.", "Sort the table.")
    start = v["initial_fraction"]
    if start > points[-1][0]:
        raise scope_error(CALC_ID, "the table ends below the charge.", "Add equilibrium data up to initial_fraction.")
    name = one_of(CALC_ID, v, "final_fraction", "distilled_share")

    def gap(x):
        for (x0, y0), (x1, y1) in zip(points, points[1:], strict=False):
            if x <= x1:
                return y0 + (y1 - y0) * (x - x0) / (x1 - x0) - x
        return 0.0

    def integral(low):
        nodes = [low, *(x for x, _ in points if low < x < start), start]
        total = 0.0
        for a, b in zip(nodes, nodes[1:], strict=False):
            one, two = gap(a), gap(b)
            if min(one, two) <= 0.0:
                raise scope_error(
                    CALC_ID, f"y is not above x between {a:.4g} and {b:.4g}.", "An azeotrope ends the distillation."
                )
            close = abs(two / one - 1.0) < 1e-9
            total += (b - a) / one if close else (b - a) * math.log(two / one) / (two - one)
        return total

    if name == "final_fraction":
        x = v["final_fraction"]
        if x >= start:
            raise value_error(CALC_ID, "the still loses its light component.", "Take final_fraction below the start.")
    else:
        goal, low = -math.log(1.0 - v["distilled_share"]), start
        while integral(low) < goal:
            low *= 0.5
            if low < 1e-12 * start:
                raise scope_error(CALC_ID, "the still would be free of the light component.", "Distil less.")
        x = bisect(lambda x: goal - integral(x), low, start, 100)
    total = integral(x)
    share = -math.expm1(-total)
    if share < 1e-9:
        raise scope_error(CALC_ID, "almost nothing is distilled.", "Take an end that lies farther from the start.")
    mean = (start - (1.0 - share) * x) / share
    if sum(1 for a, _ in points if x < a < start) < 2:
        ctx.warn("few_points", "Fewer than two points of the table lie between start and end: the curve is coarse.")
    out = {
        "final_still": x,
        "distilled": share,
        "average_distillate": mean,
        "light_recovery": share * mean / start,
        "integral": total,
    }
    if v["charge"] is not None:
        out["distillate"], out["residue"] = share * v["charge"], (1.0 - share) * v["charge"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Simple batch distillation integrated from measured x-y data (Rayleigh)",
        version="1.0.0",
        summary=(
            "Residue, distillate and average composition of a batch still without a column for a mixture that has "
            "no constant relative volatility, from a table of equilibrium data."
        ),
        keywords=(
            "Rayleigh equation graphical integration",
            "batch still equilibrium data",
            "differential distillation non-ideal",
            "isopropanol water batch distillation",
            "simple distillation x-y table",
            "瑞利公式 图解积分",
            "简单蒸馏 平衡数据",
            "微分蒸馏",
            "间歇蒸馏釜 残液组成",
            "非理想体系简单蒸馏",
        ),
        inputs=(
            Param(
                "equilibrium",
                "Equilibrium data with rising liquid fraction.",
                kind="table",
                min_rows=2,
                max_rows=30,
                fields=(
                    fraction("liquid", "Mole fraction of the light component in the liquid.", "x_i"),
                    fraction("vapor", "Mole fraction in the vapour in equilibrium.", "y_i"),
                ),
            ),
            inner_fraction("initial_fraction", "Mole fraction of the light component in the charge.", "x_0"),
            inner_fraction("final_fraction", "Mole fraction in the still at the end.", "x_W", required=False),
            inner_fraction("distilled_share", "Share of the moles that is boiled off.", "δ", required=False),
            positive("charge", "Charge.", "kmol", "W_0", required=False),
        ),
        outputs=(
            Output("final_still", "Mole fraction of the light component in the still at the end.", "1", "x_e"),
            Output("distilled", "Share of the moles that is boiled off.", "1", "δ_D"),
            Output("average_distillate", "Mole fraction of the light component in the whole distillate.", "1", "x_D"),
            Output("light_recovery", "Share of the light component that is boiled off.", "1", "φ_1"),
            Output("integral", "Value of the integral, ln(W_0/W_1).", "1", "I_R"),
            Output("distillate", "Distillate.", "kmol", "D"),
            Output("residue", "Residue.", "kmol", "W_1"),
        ),
        formulas=(
            "ln(W_0/W_1) = ∫dx/(y − x) from x_e to x_0",
            "straight line between two points: ∫dx/(y − x) = Δx·ln(d_2/d_1)/(d_2 − d_1), d = y − x",
            "δ_D = 1 − W_1/W_0",
            "x_D = [x_0 − (1 − δ_D)·x_e]/δ_D",
            "φ_1 = δ_D·x_D/x_0",
            "D = δ_D·W_0, W_1 = W_0 − D",
        ),
        assumptions=(
            "The vapour leaves in equilibrium with the well mixed liquid and is condensed completely.",
            (
                "Straight lines between the points of the table; the point (0, 0) is added when the table does not "
                "reach zero."
            ),
        ),
        limitations=(
            (
                "The result is as good as the table: put more points where the curve bends and near the end of the "
                "distillation."
            ),
            "An azeotrope cannot be crossed; the data must have y above x over the whole range.",
        ),
        sources=(
            RAYLEIGH,
            NPTEL,
        ),
        related=(
            "mechanical/X-2201",
            "mechanical/X-2204",
            "mechanical/X-1201",
            "mechanical/X-1203",
        ),
        formula=_formula,
    )
)
