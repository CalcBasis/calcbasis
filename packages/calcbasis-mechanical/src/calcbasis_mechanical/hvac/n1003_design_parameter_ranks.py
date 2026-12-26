"""mechanical/N-1003 — which value of a weather record a design parameter takes."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50019_STATISTICS

CALC_ID = "mechanical/N-1003"


def _formula(v, ctx):
    years = int(v["years"])
    kind = v["parameter"]
    per_year, days = {
        "heating": (5, True),
        "winter_air_conditioning": (1, True),
        "summer_daily_mean": (5, True),
        "summer_dry_bulb": (50, False),
        "summer_wet_bulb": (50, False),
        "summer_enthalpy": (7, False),
    }[kind]
    total = per_year * years
    rank = total + 1
    if years < 10:
        ctx.warn(
            "record_too_short",
            "Clause 4.2.24 wants at least ten years and says a shorter record has to be corrected, which the "
            "standard does not say how to do.",
        )
    elif years < 30:
        ctx.warn(
            "record_under_thirty",
            "Clause 4.2.24 wants about thirty years; a shorter record may be used for the years it really has.",
        )
    out = {
        "rank": float(rank),
        "not_guaranteed": float(per_year),
        "total_not_guaranteed": float(total),
        "counts_days": 1.0 if days else 0.0,
        "from_cold": 1.0 if kind in ("heating", "winter_air_conditioning") else 0.0,
    }
    rows = v["record"] or ()
    out["rows_given"] = float(len(rows))
    if rows:
        values = [r["value"] for r in rows]
        ordered = sorted(values) if out["from_cold"] else sorted(values, reverse=True)
        if list(values) != ordered:
            ctx.warn(
                "record_not_sorted",
                "The values were not in the order the clause sorts them, so they were sorted here before the "
                "design value was taken.",
            )
        if len(ordered) >= rank:
            out["design_value"] = ordered[rank - 1]
            out["rows_short"] = 0.0
        else:
            out["rows_short"] = float(rank - len(ordered))
            ctx.warn(
                "record_too_few_rows",
                "The table stops before the rank of the design value, so only the rank is reported.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Outdoor design parameters ranked out of the record of a weather station (GB 50019 section 4.2)",
        version="1.0.0",
        summary=(
            "Rank that an outdoor design parameter takes in the sorted record of a weather station, after clauses "
            "4.2.1 to 4.2.9 and 4.2.24 of GB 50019: the heating temperature is the value that leaves five days a "
            "year out, the winter air conditioning temperature one day, the summer temperatures fifty hours and "
            "the summer enthalpy seven hours, so over n years the design value is the one at rank 5n+1, n+1, "
            "50n+1 or 7n+1 of the sorted record."
        ),
        keywords=(
            "outdoor design parameter statistics",
            "not guaranteed days",
            "not guaranteed hours",
            "ranking of a weather record",
            "years of record",
            "不保证天数",
            "不保证小时数",
            "室外计算参数统计",
            "累年排序",
            "气象资料年份",
        ),
        inputs=(
            Param("years", "Years the record covers.", symbol="n", hard_min=1.0, hard_max=100.0, whole=True),
            Param(
                "parameter",
                "Design parameter that is wanted. The heating temperature and the summer daily mean leave five days a year out, the winter air conditioning temperature one day, the summer dry bulb and wet bulb fifty hours and the summer enthalpy seven hours.",
                kind="choice",
                choices=[
                    "heating",
                    "winter_air_conditioning",
                    "summer_daily_mean",
                    "summer_dry_bulb",
                    "summer_wet_bulb",
                    "summer_enthalpy",
                ],
                default="heating",
                default_reason="the outdoor design temperature for heating",
            ),
            Param(
                "record",
                "Part of the record sorted towards the design value: the coldest daily means first for a winter parameter, the hottest values first for a summer one. Leave the table out to get the rank alone.",
                kind="table",
                min_rows=1,
                max_rows=60,
                required=False,
                fields=(
                    Param("value", "One value of the record.", unit="degC", symbol="x", hard_min=-80.0, hard_max=70.0),
                ),
            ),
        ),
        outputs=(
            Output(
                "rank",
                (
                    "Place the design value takes in the sorted record, counted from the coldest for a winter parameter "
                    "and from the hottest for a summer one."
                ),
                "1",
                "r",
            ),
            Output(
                "not_guaranteed", "Days or hours a year the design value is not held, as the clause sets it.", "1", "d"
            ),
            Output(
                "total_not_guaranteed",
                "Days or hours of the whole record that lie beyond the design value.",
                "1",
                "d_t",
            ),
            Output("counts_days", "1 when the clause counts days, 0 when it counts hours.", "1", "c"),
            Output(
                "from_cold",
                "1 when the record is sorted from the coldest, 0 when it is sorted from the hottest.",
                "1",
                "s",
            ),
            Output("design_value", "Value at that rank, when the table reaches it.", "degC", "x_d"),
            Output("rows_given", "Values the table holds.", "1", "n_r"),
            Output("rows_short", "Values still missing before the rank is reached.", "1", "n_s"),
        ),
        formulas=(
            "heating and summer daily mean: r = 5n + 1",
            "winter air conditioning: r = n + 1",
            "summer dry bulb and wet bulb: r = 50n + 1",
            "summer enthalpy: r = 7n + 1",
        ),
        assumptions=(
            (
                "The record is the one of a station near the site, over the years clause 4.2.24 wants, with no gap in "
                "it."
            ),
            (
                "Every day of the record counts the same, which is what the ranking of the explanation of clause "
                "4.2.1 does."
            ),
            "The values handed in are already sorted the way the explanation sorts them.",
        ),
        limitations=(
            (
                "This gives the rank and, where the table reaches it, the value. Sorting a whole record of thirty "
                "years is work for a weather data tool, not for a table of sixty rows."
            ),
            (
                "Clause 4.2.24 wants about thirty years, at least ten, and says a shorter record has to be corrected. "
                "How to correct it is not in the standard."
            ),
            (
                "The summer enthalpy is ranked over the same hour of the day, 24 ranks in all, so its rank holds for "
                "one hour of the day at a time."
            ),
            "The design wet bulb is ranked on its own, not taken from the design dry bulb hour.",
        ),
        sources=(GB_50019_STATISTICS,),
        related=(
            "mechanical/N-1002",
            "mechanical/N-1001",
            "mechanical/N-2101",
            "mechanical/N-2001",
        ),
        formula=_formula,
    )
)
