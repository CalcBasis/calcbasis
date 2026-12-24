"""mechanical/C-6901 — Pile compression test: ultimate load and design value (JGJ 106)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50007, jgj106, not_negative, positive, zero

CALC_ID = "mechanical/C-6901"
SCOPE = "Follows JGJ 106-2014 and GB 50007-2011. GB 55003-2021 overrides them where they differ; regional codes may set other values."


def _formula(v, ctx):
    rows = [(r["load"], r["settlement"]) for r in v["readings"]]
    for (a, b), (c, d) in zip(rows, rows[1:], strict=False):
        if c <= a or d < b:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the loads must grow from row to row, and the settlements must not shrink.",
                hint="Give the loading steps only.",
            )
    size, unstable = v["pile_diameter"], v["unstable_load"]
    if unstable is not None and all(abs(unstable - q) > 1e-6 * q for q, _ in rows):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: unstable_load is not one of the steps.",
            hint="Give the load of the step that did not come to rest within 24 h.",
        )
    limit = 40.0 if size < 0.8 * (1.0 - 1e-9) else 50.0 * size
    limit += v["elastic_shortening"]
    before, ultimate, found = (0.0, 0.0), None, 0.0
    last = None
    for load, sink in rows:
        step = sink - before[1]
        if last is not None and last > 0.0:
            if step > 5.0 * last and sink > 40.0:
                ultimate, found = before[0], 1.0
                break
            if unstable is not None and abs(unstable - load) <= 1e-6 * load and step >= 2.0 * last:
                ultimate, found = before[0], 2.0
                break
        if sink > limit * (1.0 + 1e-12):
            ultimate = before[0] + (load - before[0]) * (limit - before[1]) / step
            found = 3.0
            break
        before, last = (load, sink), step
    # a steep drop at the next step decides before the settlement limit
    if found == 3.0:
        index = [q for q, _ in rows].index(before[0]) if before[0] > 0.0 else -1
        for i in range(index + 1, len(rows)):
            older = rows[i - 1][1] - (rows[i - 2][1] if i >= 2 else 0.0) if i >= 1 else 0.0
            if older > 0.0 and rows[i][1] - rows[i - 1][1] > 5.0 * older and rows[i][1] > 40.0:
                ultimate = min(ultimate, rows[i - 1][0])
                break
    if ultimate is None:
        ultimate = rows[-1][0]
        ctx.warn(
            "not_failed",
            f"The pile did not fail. The ultimate load is at least {ultimate:.4g} kN, and this load is used.",
        )
    result = {"ultimate_load": ultimate, "criterion": found, "settlement_limit": limit}
    values = sorted([ultimate, *(r["ultimate"] for r in v["other_piles"] or [])])
    number = len(values)
    kept = list(values)
    if number < 3 or v["piles_below_cap"] == "three_or_fewer":
        standard = values[0]
        if number < 3:
            ctx.warn(
                "few_tests",
                "At least 3 piles and 1 % of the piles must be tested. With fewer, the lowest value is used.",
            )
    else:
        while len(kept) > 1 and kept[-1] - kept[0] > 0.3 * sum(kept) / len(kept) * (1.0 + 1e-12):
            kept.pop()
        if len(kept) < number:
            ctx.warn(
                "wide_range",
                f"The values differ by more than 30 % of their mean. {number - len(kept)} high value(s) were left out. Find the reason, and test more piles if needed.",
            )
        standard = sum(kept) / len(kept)
    mean = sum(values) / number
    return {
        "characteristic_value": standard / 2.0,
        "standard_ultimate": standard,
        **result,
        "mean_ultimate": mean,
        "value_range": 100.0 * (values[-1] - values[0]) / mean,
        "pile_number": float(number),
        "values_used": float(len(kept)) if standard != values[0] else 1.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pile compression test: ultimate load and design value (JGJ 106)",
        version="1.0.0",
        summary="Ultimate load of a pile from the steps of a static compression test, then the mean of several piles and the characteristic value, to JGJ 106-2014, 4.4, and GB 50007-2011, Appendix Q.",
        keywords=(
            "static load test",
            "pile load test",
            "ultimate bearing capacity",
            "Q-s curve",
            "steep drop",
            "characteristic value",
            "单桩静载试验",
            "竖向抗压静载试验",
            "极限承载力",
            "Q-s 曲线",
            "陡降段",
            "单桩承载力特征值",
            "极差",
            "JGJ 106",
        ),
        inputs=(
            Param(
                "readings",
                "Load steps with the settlement at the end of each step.",
                kind="table",
                min_rows=3,
                max_rows=60,
                fields=(
                    positive("load", "Load of the step.", "kN", "Q_i"),
                    not_negative("settlement", "Total settlement at the pile head.", "mm", "s_i"),
                ),
            ),
            positive("pile_diameter", "Diameter of the pile at its tip.", "m", "D"),
            not_negative(
                "unstable_load",
                "Load step that did not come to rest within 24 h, if there was one.",
                "kN",
                "Q_un",
                False,
            ),
            zero(
                "elastic_shortening",
                "Extra settlement for the shortening of a pile longer than 40 m (mechanical/C-6705).",
                "mm",
                "s_e",
                "piles up to 40 m; leaving it out is on the safe side",
            ),
            Param(
                "other_piles",
                "Ultimate loads of the other piles that were tested in the same ground.",
                kind="table",
                required=False,
                min_rows=1,
                max_rows=50,
                fields=(positive("ultimate", "Ultimate load.", "kN", "Q_uk"),),
            ),
            Param(
                "piles_below_cap",
                "Number of piles below one cap. With three or fewer the lowest value counts.",
                kind="choice",
                choices=("more_than_three", "three_or_fewer"),
                default="three_or_fewer",
                default_reason="the lowest value is on the safe side",
            ),
        ),
        outputs=(
            Output("characteristic_value", "Characteristic value of the bearing capacity.", "kN", "R_a"),
            Output("standard_ultimate", "Ultimate load that stands for all piles.", "kN", "Q_us"),
            Output("ultimate_load", "Ultimate load of this pile.", "kN", "Q_u"),
            Output(
                "criterion",
                "Rule that decided: 1 steep drop, 2 no rest within 24 h, 3 settlement limit, 0 largest load.",
                "1",
                "k",
            ),
            Output("settlement_limit", "Settlement limit for a slow curve.", "mm", "s_lim"),
            Output("mean_ultimate", "Mean of all piles.", "kN", "Q_m"),
            Output("value_range", "Largest less smallest value over the mean.", "percent", "δ"),
            Output("pile_number", "Number of piles tested.", "1", "n"),
            Output("values_used", "Number of values in the result.", "1", "n_u"),
        ),
        formulas=(
            "1: Δs_i > 5·Δs_(i−1) and s_i > 40 mm: Q_u = Q_(i−1)",
            "2: Δs_i ≥ 2·Δs_(i−1) and no rest within 24 h: Q_u = Q_(i−1)",
            "3: Q_u at s_lim = 40 mm, from D = 0.8 m on 0.05·D, plus s_e",
            "δ = (Q_max − Q_min)/Q_m ≤ 30 %: Q_us = Q_m",
            "up to 3 piles below the cap or fewer than 3 tests: Q_us = Q_min",
            "R_a = Q_us/2",
        ),
        assumptions=(
            "Between two steps the curve is straight.",
            "When the values differ too much, the highest one is left out until the range is 30 % or less, as in the example of the commentary to 4.4.3.",
        ),
        limitations=(
            SCOPE,
            "Look at the s-lg t curves too. A step where the end of the curve bends down also marks failure.",
            "The test pile must stand long enough after driving or concreting before the test (3.2.5).",
            "An engineer has to judge why values differ. Leaving out high values is only a start.",
        ),
        sources=(
            jgj106("4.3.7 and 4.4.2 to 4.4.4", "Steep drop, settlement limits, statistics and safety factor 2."),
            gb50007("Appendix Q", "Static load test of a single pile."),
        ),
        related=(
            "mechanical/C-6903",
            "mechanical/C-6902",
            "mechanical/C-6101",
            "mechanical/C-6705",
        ),
        formula=_formula,
    )
)
