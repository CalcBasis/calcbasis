"""mechanical/M-3109 — life of a machine with several rolling bearings."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._bearing import positive
from .m3108_bearing_reliability import LOG_90, SLOPE, WEIBULL

CALC_ID = "mechanical/M-3109"

SERIES = Source(
    title="Reliability of bearings in series",
    license_status="own_derivation",
    note="The system runs as long as every bearing does, so the reliabilities multiply. With the same Weibull slope "
    "for all, L_sys^(−e) = Σ N_i·L_i^(−e).",
)


def _formula(v, ctx):
    slope = v["weibull_slope"]
    parts = [row["quantity"] * row["basic_life"] ** -slope for row in v["bearings"]]
    total = sum(parts)
    life = total ** (-1.0 / slope)
    out = {
        "system_life": life,
        "life_over_weakest": life / min(row["basic_life"] for row in v["bearings"]),
        "largest_share": max(parts) / total * 100.0,
        "critical_row": float(parts.index(max(parts)) + 1),
    }
    if v["service_time"] is not None:
        out["system_reliability"] = math.exp(-LOG_90 * (v["service_time"] / life) ** slope) * 100.0
    if v["required_life"] is not None:
        out["life_ratio"] = life / v["required_life"]
        # every bearing gets the same life
        count = sum(row["quantity"] for row in v["bearings"])
        out["required_single_life"] = v["required_life"] * count ** (1.0 / slope)
        if life < v["required_life"]:
            ctx.warn(
                "system_life_too_short",
                f"The bearings together reach {life:.4g} h, {life / v['required_life'] * 100:.0f} % of the required "
                f"life. Row {out['critical_row']:.0f} takes the largest share.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="System life of several rolling bearings",
        version="1.0.0",
        summary=(
            "L10 life of a shaft, gearbox or machine with several rolling bearings, which is shorter than that of its "
            "weakest bearing, the bearing that limits it, the reliability after a service time and the life each "
            "bearing needs for a required system life."
        ),
        keywords=(
            "bearing system life",
            "several bearings",
            "gearbox bearing life",
            "combined L10",
            "system reliability",
            "Weibull",
            "轴承系统寿命",
            "多轴承寿命",
            "系统可靠度",
            "减速机轴承寿命",
            "轴承组寿命",
        ),
        inputs=(
            Param(
                "bearings",
                "Bearings of the system, one row for each size and load.",
                kind="table",
                fields=(
                    positive("basic_life", "Basic rating life L10 in hours, from mechanical/M-3101.", "h", "L_i", True),
                    Param(
                        "quantity",
                        "Number of bearings with this life.",
                        symbol="N_i",
                        default=1.0,
                        default_reason="one bearing",
                        hard_min=1.0,
                        whole=True,
                    ),
                ),
                min_rows=1,
            ),
            positive("service_time", "Running time for which the reliability is wanted (optional).", "h", "t"),
            positive("required_life", "Required L10 life of the system (optional).", "h", "L_req"),
            SLOPE,
        ),
        outputs=(
            Output("system_life", "Life that 90 % of the systems reach without a bearing failure.", "h", "L_sys"),
            Output("life_over_weakest", "System life over the life of the weakest bearing.", "1", "L_sys/L_min"),
            Output("critical_row", "Row that lowers the system life most.", "1"),
            Output("largest_share", "Share of this row in the failures.", "percent"),
            Output("system_reliability", "Reliability of the system after the time t.", "percent", "S_t"),
            Output("life_ratio", "System life over required life.", "1", "L_sys/L_req"),
            Output("required_single_life", "L10 life each bearing needs if all are equal.", "h", "L_1"),
        ),
        formulas=(
            "L_sys = (Σ N_i·L_i^(−e))^(−1/e)",
            "S_t = 100·exp[−ln(100/90)·(t/L_sys)^e]",
            "L_1 = L_req·(Σ N_i)^(1/e)",
        ),
        assumptions=(
            "The system stops when the first bearing fails; the bearings fail independently of each other.",
            "All bearings have the same Weibull slope and run at the same time.",
        ),
        limitations=(
            "Only rolling fatigue of the bearings counts; gears, seals and lubrication are not included.",
            "Give all lives in hours of the same operation; bearings that run only part of the time need their life "
            "in hours of the machine.",
        ),
        sources=(SERIES, WEIBULL),
        related=("mechanical/M-3101", "mechanical/M-3108", "mechanical/M-3106"),
        formula=_formula,
    )
)
