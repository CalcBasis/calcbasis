"""mechanical/H-1406 — several heat sources on one base plate."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import coefficient, own, positive, scope_error, temperature

CALC_ID = "mechanical/H-1406"


MAX_SOURCES = 8
WAVES = 128
PLATE = own(
    "Heat sources on a rectangular plate",
    "Derived by separation of variables for a plate with insulated edges, even flux over each source and a surface "
    "coefficient on the other side; compared with a finite volume solution.",
)


def _waves(place: float, side: float, whole: float) -> list[tuple[float, float, float]]:
    """Per wave number: strength of the source, its cosine at the middle and the mean of the cosine over it."""
    out = [(side / whole, 1.0, 1.0)]
    for m in range(1, WAVES + 1):
        u = m * math.pi * side / (2.0 * whole)
        c = math.cos(m * math.pi * place / whole)
        share = m / (WAVES + 1)  # a weight that falls to zero smoothly takes the ripple of the cut away
        weight = 1.0 if share < 0.5 else math.cos(math.pi * (share - 0.5)) ** 2
        out.append((4.0 / (m * math.pi) * c * math.sin(u), c * weight, c * math.sin(u) / u))
    return out


def _formula(v, ctx):
    a, b, t = v["plate_length"] / 1000.0, v["plate_width"] / 1000.0, v["thickness"] / 1000.0
    k, h, rows = v["conductivity"], v["coefficient"], v["sources"]
    boxes = [tuple(r[n] / 1000.0 for n in ("x", "y", "length", "width")) for r in rows]
    for i, (x, y, p, q) in enumerate(boxes, 1):
        if min(x - p / 2.0, y - q / 2.0, a - x - p / 2.0, b - y - q / 2.0) < -1e-9:
            raise scope_error(CALC_ID, f"source {i} reaches over the edge of the plate.", "Check x, y and its sides.")
        if p < a / 40.0 or q < b / 40.0:
            raise scope_error(
                CALC_ID, f"source {i} is narrower than a fortieth of the plate.", "Use mechanical/H-1405 for it."
            )
        for j, (x2, y2, p2, q2) in enumerate(boxes[: i - 1], 1):
            if abs(x - x2) < (p + p2) / 2.0 - 1e-9 and abs(y - y2) < (q + q2) / 2.0 - 1e-9:
                raise scope_error(CALC_ID, f"sources {j} and {i} overlap.", "Check their places.")
    total = sum(r["heat_flow"] for r in rows)
    if total <= 0.0:
        raise scope_error(CALC_ID, "no source gives off heat.", "Check heat_flow.")
    count = len(rows)
    along = [_waves(x, p, a) for x, _, p, _ in boxes]
    across = [_waves(y, q, b) for _, y, _, q in boxes]
    flux = [r["heat_flow"] / (p * q) for r, (_, _, p, q) in zip(rows, boxes, strict=True)]
    even = (t / k + 1.0 / h) / (a * b)
    # rise of source i by source j, in the middle and in the mean
    middle = [[even * r["heat_flow"] for r in rows] for _ in rows]
    mean = [list(r) for r in middle]
    for m in range(WAVES + 1):
        for n in range(WAVES + 1):
            if m == n == 0:
                continue
            beta = math.pi * math.hypot(m / a, n / b)
            th = math.tanh(beta * t)
            factor = (k * beta + h * th) / (k * beta * th + h) / (k * beta)
            points = [
                (along[i][m][1] * across[i][n][1], along[i][m][2] * across[i][n][2], middle[i], mean[i])
                for i in range(count)
            ]
            for j in range(count):
                strength = flux[j] * along[j][m][0] * across[j][n][0] * factor
                for at_middle, over, row, row_mean in points:
                    row[j] += strength * at_middle
                    row_mean[j] += strength * over
    base = v["coolant_temperature"]
    peaks = [sum(r) for r in middle]
    top = max(range(count), key=peaks.__getitem__)
    out = {
        "hottest": top + 1,
        "highest_temperature": base + peaks[top],
        "neighbour_rise": peaks[top] - middle[top][top],
        "plate_mean": base + total / (a * b * h),
        "total_heat": total,
    }
    for i in range(count):
        out[f"mean_{i + 1}"] = base + sum(mean[i])
        out[f"middle_{i + 1}"] = base + peaks[i]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Several heat sources on one plate: temperature of each",
        version="1.0.0",
        summary=(
            "Mean and middle temperature of up to eight rectangular heat sources anywhere on a rectangular plate "
            "that is cooled on its other side, with the part that each owes to its neighbours, by an exact "
            "series."
        ),
        keywords=(
            "multiple heat sources on heat sink",
            "thermal superposition plate",
            "component temperature heat sink base",
            "power module base plate temperature",
            "thermal coupling heat sources",
            "多热源温升叠加",
            "多个热源散热底板",
            "功率器件布置温度",
            "热耦合",
            "散热器底板多芯片",
        ),
        inputs=(
            positive("plate_length", "Length of the plate, along x.", "mm", "a"),
            positive("plate_width", "Width of the plate, along y.", "mm", "b"),
            positive("thickness", "Thickness of the plate.", "mm", "t"),
            positive("conductivity", "Conductivity of the plate.", "W/(m*K)", "k"),
            coefficient(
                "coefficient",
                "Coefficient on the cooled side, per area of the plate; with fins their whole effect.",
                "h",
            ),
            temperature("coolant_temperature", "Temperature of the coolant.", "t_k"),
            Param(
                "sources",
                "Heat sources with their middle measured from one corner of the plate.",
                kind="table",
                fields=(
                    positive("x", "Middle along the length.", "mm", "x_i"),
                    positive("y", "Middle along the width.", "mm", "y_i"),
                    positive("length", "Side along the length.", "mm", "l_i"),
                    positive("width", "Side along the width.", "mm", "w_i"),
                    Param("heat_flow", "Heat flow of the source.", unit="W", symbol="Q_i", hard_min=0.0),
                ),
                max_rows=MAX_SOURCES,
            ),
        ),
        outputs=(
            *(
                Output(f"mean_{i}", f"Mean temperature of source {i}.", "degC", f"t_m{i}")
                for i in range(1, MAX_SOURCES + 1)
            ),
            *(
                Output(f"middle_{i}", f"Temperature in the middle of source {i}.", "degC", f"t_c{i}")
                for i in range(1, MAX_SOURCES + 1)
            ),
            Output("hottest", "Number of the source with the hottest middle.", "1", "i_x"),
            Output("highest_temperature", "Its temperature.", "degC", "t_x"),
            Output("neighbour_rise", "Part of its rise that comes from the other sources.", "delta_degC", "Δt_n"),
            Output("plate_mean", "Mean temperature of the cooled side.", "degC", "t_p"),
            Output("total_heat", "Heat flow of all sources.", "W", "Q"),
        ),
        formulas=(
            "t(x, y) = t_k + Q/(a·b)·(t/k + 1/h) + Σ_{m,n} A_mn·cos(m·π·x/a)·cos(n·π·y/b)",
            "A_mn = Σ_i Q_i/(l_i·w_i)·c_m(i)·c_n(i)·φ(β)/(k·β), β = π·√((m/a)² + (n/b)²)",
            ("c_m(i) = 4/(m·π)·cos(m·π·x_i/a)·sin(m·π·l_i/(2·a)), c_0(i) = l_i/a; c_n(i) likewise with y_i, w_i, b"),
            "φ(β) = (k·β + h·tanh(β·t))/(k·β·tanh(β·t) + h)",
            "mean over a source: cos(m·π·x/a) becomes cos(m·π·x_i/a)·sin(u)/u, u = m·π·l_i/(2·a)",
            "t_p = t_k + Q/(a·b·h); Δt_n: the same sum without the source itself",
        ),
        assumptions=(
            "Each source gives off its heat evenly over its area; the rest of the plate is insulated.",
            "The coefficient is the same over the whole cooled side.",
        ),
        limitations=(
            (
                "Heat sinks with a fan or flow along the plate cool the front better than the end: the coefficient is "
                "then not even."
            ),
            "Resistance between source and plate comes on top: see mechanical/H-1402.",
        ),
        sources=(PLATE,),
        related=(
            "mechanical/H-1405",
            "mechanical/H-1402",
            "mechanical/H-1303",
            "mechanical/H-1101",
        ),
        formula=_formula,
    )
)
