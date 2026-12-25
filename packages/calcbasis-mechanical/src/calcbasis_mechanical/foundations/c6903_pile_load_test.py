"""mechanical/C-6903 — Pile capacity from a load test: Davisson, IS 2911, hyperbolic."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import fhwa_soils, gec8, is2911_4, not_negative, positive

CALC_ID = "mechanical/C-6903"

SCOPE = "Follows the FHWA manual for the Davisson offset and IS 2911 (Part 4):1985 for the safe load."


def _crossing(points, limit):
    """Load at which the curve first goes below the settlement limit(load), or None."""
    before = (0.0, 0.0)
    for load, settlement in points:
        over = settlement - limit(load)
        if over >= 0.0:
            old = before[1] - limit(before[0])
            return before[0] + (load - before[0]) * (-old) / (over - old)
        before = (load, settlement)
    return None


def _formula(v, ctx):
    points = [(r["load"], r["settlement"]) for r in v["readings"]]
    for (a, b), (c, d) in zip(points, points[1:], strict=False):
        if c <= a or d < b:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the loads must grow from row to row, and the settlements must not shrink.",
                hint="Give the loading branch only, without unloading and reloading.",
            )
    size = 1000.0 * v["pile_diameter"]
    most = points[-1][0]
    result = {}
    if v["axial_rigidity"] is not None and v["pile_length"] is not None:
        slope = 1000.0 * v["pile_length"] / v["axial_rigidity"]
        offset = 3.81 + size / 120.0 if size <= 610.0 * (1.0 + 1e-9) else size / 30.0
        failure = _crossing(points, lambda q: q * slope + offset)
        result["offset"] = offset
        if failure is None:
            ctx.warn(
                "not_failed", f"The curve does not reach the Davisson line. The capacity is more than {most:.4g} kN."
            )
        else:
            result |= {"failure_load": failure, "failure_settlement": failure * slope + offset}
        counted = failure if failure is not None else most
        result["allowable_load"] = counted / v["safety_factor"]
    elif v["axial_rigidity"] is not None or v["pile_length"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the Davisson line needs axial_rigidity and pile_length.",
            hint="Leave both out for the other two methods.",
        )
    small, large = _crossing(points, lambda q: 12.0), _crossing(points, lambda q: 0.10 * size)
    if small is None:
        ctx.warn(
            "small_settlement",
            "The pile settled less than 12 mm. The largest test load stands in for the load at 12 mm.",
        )
    first = 2.0 / 3.0 * (small if small is not None else most)
    second = 0.5 * (large if large is not None else most)
    result |= {"safe_load_is2911": min(first, second), "load_12": small if small is not None else most}
    if large is not None:
        result["load_tenth"] = large
    used = points[int(v["skip_rows"]) :]
    if len(used) >= 3 and all(s > 0.0 for _, s in used):
        xs, ys = [s for _, s in used], [s / q for q, s in used]
        n, mx, my = len(used), sum(xs) / len(used), sum(ys) / len(used)
        spread = sum((x - mx) ** 2 for x in xs)
        rise = sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True)) / spread if spread > 0.0 else 0.0
        if rise > 0.0:
            start = my - rise * mx
            total = sum((y - my) ** 2 for y in ys)
            misses = sum((y - start - rise * x) ** 2 for x, y in zip(xs, ys, strict=True))
            result |= {"hyperbolic_load": 1.0 / rise, "fit": 1.0 - misses / total, "rows_used": float(n)}
            if start > 0.0:
                result["first_stiffness"] = 1.0 / start
            if 1.0 / rise > 1.5 * most:
                ctx.warn(
                    "far_extrapolation",
                    "The hyperbola gives more than 1.5 times the largest test load. Do not rely on it.",
                )
        else:
            ctx.warn(
                "no_hyperbola",
                "Settlement over load does not grow with the settlement, so there is no hyperbola through these points.",
            )
    if v["load"] is not None:
        allowed = result.get("allowable_load", result["safe_load_is2911"])
        result["utilization"] = use = 100.0 * v["load"] / allowed
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is {use:.4g} % of the resistance.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Pile capacity from a load test: Davisson, IS 2911, hyperbolic",
        version="1.0.0",
        summary="Failure load of a pile from the load and settlement points of a static test by the Davisson offset, the safe load to IS 2911 Part 4, and the ultimate load of a hyperbola through the points.",
        keywords=(
            "static load test",
            "Davisson",
            "offset limit",
            "load settlement curve",
            "Chin",
            "hyperbolic extrapolation",
            "safe load",
            "IS 2911",
            "静载试验",
            "单桩极限承载力",
            "荷载沉降曲线",
            "Davisson 法",
            "双曲线法",
            "试桩",
        ),
        inputs=(
            Param(
                "readings",
                "Load steps of the test, without the zero step.",
                kind="table",
                min_rows=2,
                max_rows=60,
                fields=(
                    positive("load", "Load at the pile head.", "kN", "Q_i"),
                    not_negative("settlement", "Settlement of the pile head at the end of the step.", "mm", "s_i"),
                ),
            ),
            positive("pile_diameter", "Diameter or width of the pile.", "m", "b"),
            positive("pile_length", "Length of the pile, for the Davisson line.", "m", "L", False),
            positive("axial_rigidity", "Axial rigidity E·A of the pile, for the Davisson line.", "kN", "EA", False),
            positive(
                "safety_factor",
                "Safety factor on the Davisson load.",
                "1",
                "F_S",
                default=2.0,
                default_reason="FHWA NHI-06-089, 9.15.7.6",
            ),
            Param(
                "skip_rows",
                "Hyperbola: first rows to leave out, because the start of a test often does not fit.",
                unit="1",
                symbol="n_0",
                whole=True,
                default=0.0,
                default_reason="all rows count",
                hard_min=0.0,
            ),
            positive("load", "Service load of the pile, for a check.", "kN", "N", False),
        ),
        outputs=(
            Output("failure_load", "Davisson failure load.", "kN", "Q_f"),
            Output(
                "allowable_load",
                "Davisson load over the safety factor; without failure the largest test load counts.",
                "kN",
                "Q_a",
            ),
            Output(
                "utilization",
                "Service load over the allowable load, or over the safe load of IS 2911 without the Davisson line.",
                "percent",
                "η",
            ),
            Output("failure_settlement", "Settlement at the Davisson load.", "mm", "s_f"),
            Output("offset", "Offset of the Davisson line.", "mm", "x_D"),
            Output("safe_load_is2911", "Safe load to IS 2911 (Part 4).", "kN", "Q_s"),
            Output("load_12", "Load at a settlement of 12 mm, or the largest test load.", "kN", "Q_12"),
            Output("load_tenth", "Load at a settlement of a tenth of the diameter.", "kN", "Q_10"),
            Output("hyperbolic_load", "Load that the hyperbola approaches.", "kN", "Q_h"),
            Output("fit", "Quality of the hyperbola: 1 is a perfect fit.", "1", "r²"),
            Output("first_stiffness", "Stiffness at the start of the hyperbola.", "kN/mm", "k_0"),
            Output("rows_used", "Rows that the hyperbola uses.", "1", "n_u"),
        ),
        formulas=(
            "Davisson: s_f = Q·L/EA + x_D",
            "x_D = 3.81 mm + b/120 for b ≤ 610 mm; above that b/30",
            "Q_a = Q_f/F_S",
            "IS 2911: Q_s = min(2/3·Q_12, 1/2·Q_10)",
            "hyperbola: s/Q = 1/k_0 + s/Q_h",
            "η = N/Q_a",
        ),
        assumptions=(
            "The curve is a straight line between two readings.",
            "The hyperbola is the straight line with the least squares through the points of s/Q against s.",
        ),
        limitations=(
            SCOPE,
            "The hyperbola passes the measured loads, so its load is an upper bound and not a failure load. Divide it by a larger safety factor.",
            "The Davisson line is meant for driven piles in quick tests. For drilled shafts the manual prefers the double tangent or 5 % of the diameter.",
            "IS 2911 takes 7.5 % of the bulb for under-reamed piles; this is not included. Regional rules on the number of tests are not included either.",
        ),
        sources=(
            fhwa_soils("9.15.7.3 to 9.15.7.6, equations 9-51 to 9-53", "Davisson line and safety factor."),
            is2911_4("6.1.5", "Safe load of a single pile."),
            gec8("5.3.2 and 5.4.2, equation 5.25", "Hyperbola of load and settlement, with reference to Chin (1970)."),
        ),
        related=(
            "mechanical/C-6002",
            "mechanical/C-6205",
            "mechanical/C-6211",
            "mechanical/C-6705",
        ),
        formula=_formula,
    )
)
