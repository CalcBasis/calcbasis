"""mechanical/V-7012 — rainflow cycle counting of a stress history, equivalent range and cumulative damage."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-7012"

RAINFLOW = Source(
    title="ASTM E1049, Standard Practices for Cycle Counting in Fatigue Analysis (rainflow counting); Miner, M. "
    "A., Cumulative damage in fatigue, J. Applied Mechanics 12 (1945), A159-A164",
    license_status="method_cited",
    note="Rainflow counting by the three-point rule: with Y the range of the previous pair of reversals and X the "
    "range of the latest pair, when X is not smaller than Y the range Y is counted, as a half cycle if it "
    "contains the starting point and as a full cycle otherwise, and its points are removed; what remains at "
    "the end is counted as half cycles. The algorithm is restated from memory and reproduces the example "
    "history of the standard as quoted in the documentation of the open-source rainflow package (ranges 3, 4, "
    "6, 8, 9 with 0.5, 1.5, 0.5, 1.0, 0.5 cycles). The equivalent range (Σn_i·Δσ_i^m/Σn_i)^(1/m) and the damage "
    "Σn_i/N_i with N_i = N_ref·(Δσ_ref/Δσ_i)^m follow from a straight S-N line of slope m and Miner's rule. The "
    "standard and the paper were not read.",
    url="https://github.com/iamlikeme/rainflow",
)


def reversals(series: list[float]) -> list[float]:
    """Turning points of a history: first point, local extremes, last point."""
    points = [series[0]]
    for value in series[1:]:
        if value == points[-1]:
            continue
        if len(points) >= 2 and (points[-1] - points[-2]) * (value - points[-1]) > 0.0:
            points[-1] = value
        else:
            points.append(value)
    return points


def rainflow(series: list[float]) -> list[tuple[float, float]]:
    """(range, count) pairs, count 0.5 or 1.0, by the three-point rainflow rule."""
    cycles: list[tuple[float, float]] = []
    points: list[float] = []
    for point in reversals(series):
        points.append(point)
        while len(points) >= 3:
            x = abs(points[-2] - points[-1])
            y = abs(points[-3] - points[-2])
            if x < y:
                break
            if len(points) == 3:
                cycles.append((y, 0.5))
                points.pop(0)
            else:
                cycles.append((y, 1.0))
                del points[-3:-1]
    cycles.extend((abs(a - b), 0.5) for a, b in zip(points, points[1:], strict=False))
    return cycles


def _formula(v, ctx):
    series = [row["stress"] for row in v["history"]]
    cycles = rainflow(series)
    if not cycles:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the history does not vary.",
            hint="Give the successive peaks and valleys of the stress.",
        )
    m, repeats = v["slope"], v["repetitions"]
    count = sum(n for _r, n in cycles)
    power = sum(n * r**m for r, n in cycles)
    out = {
        "cycle_count": count * repeats,
        "largest_range": max(r for r, _n in cycles),
        "equivalent_range": (power / count) ** (1.0 / m),
    }
    if (v["reference_range"] is None) != (v["reference_cycles"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: reference_range and reference_cycles go together.",
            hint="Give one point of the S-N line (a stress range and its allowed cycles), or neither.",
        )
    if v["reference_range"] is not None:
        damage = repeats * power / (v["reference_cycles"] * v["reference_range"] ** m)
        out["damage"] = damage
        if damage > 1.0:
            ctx.warn("damage_above_one", f"The damage sum is {damage:.3g}, above 1.")
    summary: dict[float, float] = {}
    for r, n in cycles:
        key = float(f"{r:.4g}")
        summary[key] = summary.get(key, 0.0) + n
    listing = ", ".join(f"{r:g} MPa × {n:g}" for r, n in sorted(summary.items(), reverse=True)[:12])
    more = "" if len(summary) <= 12 else f" and {len(summary) - 12} smaller ranges"
    ctx.warn("counted_cycles", f"Cycles counted in one pass of the history: {listing}{more}.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rainflow cycle counting, equivalent stress range and cumulative damage",
        version="1.0.0",
        summary=(
            "Counts the cycles in a history of stress peaks and valleys by the rainflow method and reduces "
            "them to the number of cycles, the largest range, the equivalent constant range for an S-N slope, "
            "and the Miner damage sum against a straight S-N line."
        ),
        keywords=(
            "rainflow counting",
            "cycle counting",
            "Miner rule",
            "cumulative damage",
            "equivalent stress range",
            "fatigue spectrum",
            "雨流计数",
            "循环计数",
            "累积损伤",
            "Miner 准则",
            "等效应力幅",
            "疲劳载荷谱",
        ),
        inputs=(
            Param(
                "history",
                "Stress history in order of time (peaks and valleys; points in between are ignored).",
                kind="table",
                fields=(Param("stress", "Stress at that instant.", unit="MPa", hard_min=-1e5, hard_max=1e5),),
                min_rows=2,
                max_rows=500,
            ),
            Param(
                "slope",
                "Exponent m of the S-N line N·Δσ^m = constant (3 for most welded details at high stress "
                "ranges, 5 beyond the knee, larger for plain material). No default.",
                unit="1",
                symbol="m",
                hard_min=1.0,
                hard_max=20.0,
            ),
            Param(
                "repetitions",
                "Number of times the history is repeated in service.",
                unit="1",
                symbol="n_r",
                default=1.0,
                default_reason="one pass of the history",
                hard_min=1.0,
            ),
            Param(
                "reference_range",
                "Stress range of one point on the S-N line (optional; gives the damage).",
                unit="MPa",
                symbol="Δσ_ref",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "reference_cycles",
                "Allowed cycles at the reference range (needed with it).",
                unit="1",
                symbol="N_ref",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("cycle_count", "Number of cycles in service (half cycles count one half).", "1", "n"),
            Output("largest_range", "Largest stress range in the history.", "MPa", "Δσ_max"),
            Output(
                "equivalent_range", "Constant range with the same damage in the same number of cycles.", "MPa", "Δσ_eq"
            ),
            Output("damage", "Miner damage sum (with the reference point).", "1", "D"),
        ),
        formulas=(
            "Δσ_eq = (Σn_i·Δσ_i^m/Σn_i)^(1/m)",
            "D = n_r·Σn_i·Δσ_i^m/(N_ref·Δσ_ref^m)",
        ),
        assumptions=(
            "A single S-N line of constant slope with no cut-off or knee; no mean stress effect; damage adds "
            "linearly regardless of the order of the cycles.",
        ),
        limitations=(
            "The design code's fatigue curve, its cut-off limit, thickness and environment corrections and the "
            "permitted damage are not included; use the counted cycles, listed in the note, with that curve.",
            "For a history repeated many times, start and end it at its largest peak so that the half cycles "
            "close into full cycles.",
        ),
        sources=(RAINFLOW,),
        related=("mechanical/V-7103", "mechanical/V-7013", "mechanical/V-7018"),
        formula=_formula,
    )
)
