"""mechanical/N-8406 — power of an electric heat storage boiler."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import JGJ_158_SYSTEM

CALC_ID = "mechanical/N-8406"


def _formula(v, ctx):
    rows = v["loads"]
    total = sum(row["load"] for row in rows)
    with_loss = v["loss_factor"] * total
    power = with_loss / (v["valley_hours"] * v["efficiency"])
    if v["efficiency"] < 0.97:
        ctx.warn("low_efficiency", "The clause asks for a thermal efficiency of at least 0.97.")
    largest = max(row["load"] for row in rows)
    out = {
        "power": power,
        "total_heat": total,
        "heat_with_loss": with_loss,
        "electricity": power * v["valley_hours"],
        "storage_capacity": with_loss,
        "largest_hour": largest,
        "load_ratio": power / largest if largest > 0.0 else 0.0,
    }
    if v["storage_efficiency"] is not None:
        out["charged_capacity"] = with_loss / v["storage_efficiency"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Power of an electric heat storage boiler charged in the valley hours (JGJ 158)",
        version="1.0.0",
        summary=(
            "Power of an electric boiler that charges a heat store in the valley hours only, after clause 3.4.2 "
            "of JGJ 158: the heat of the whole cycle with its loss factor over the valley hours and the "
            "efficiency of the boiler, with the capacity the store has to hold."
        ),
        keywords=(
            "electric heat storage boiler",
            "valley hours charging",
            "full storage heating",
            "boiler power from stored heat",
            "电蓄热锅炉",
            "低谷时段",
            "全负荷蓄热",
            "蓄热装置容量",
            "电锅炉功率",
        ),
        inputs=(
            Param(
                "loads",
                "Heat load of the building for each hour of the cycle that the store carries.",
                kind="table",
                min_rows=1,
                max_rows=48,
                fields=(
                    Param(
                        "load",
                        "Heat the building needs in this hour.",
                        unit="kW*h",
                        symbol="q_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            Param(
                "valley_hours",
                "Hours of the valley price period, when the boiler may run.",
                unit="h",
                symbol="n_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=24.0,
                default=8.0,
                default_reason="a usual valley period of eight hours",
            ),
            Param(
                "loss_factor",
                "Loss factor k of the clause, for the heat the store and the pipes lose.",
                symbol="k",
                hard_min=1.0,
                hard_max=1.5,
                soft_min=1.05,
                soft_max=1.10,
                range_reason="the clause gives 1.05 to 1.10",
                default=1.05,
                default_reason="the lower value of the clause",
            ),
            Param(
                "efficiency",
                "Thermal efficiency of the electric boiler. The clause asks for at least 0.97.",
                symbol="η",
                hard_min=0.0,
                hard_max=1.0,
                default=0.97,
                default_reason="the least the clause allows",
            ),
            Param(
                "storage_efficiency",
                "Efficiency of the store itself: the heat it gives out over the heat put in, when it is to be reported.",
                unit="1",
                symbol="η_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
            ),
        ),
        outputs=(
            Output("power", "Power of the electric boiler.", "kW", "N"),
            Output("total_heat", "Heat of the whole cycle.", "kW*h", "Σq"),
            Output("heat_with_loss", "That heat with the loss factor.", "kW*h", "Q_k"),
            Output("electricity", "Electricity the boiler takes over the valley hours.", "kW*h", "W"),
            Output(
                "storage_capacity",
                "Heat the store has to hold, which is the heat of the cycle with its loss.",
                "kW*h",
                "Q_s",
            ),
            Output(
                "charged_capacity",
                "Heat that has to be put into the store when its own efficiency is given.",
                "kW*h",
                "Q_c",
            ),
            Output("largest_hour", "Largest load of one hour.", "kW*h", "q_1"),
            Output("load_ratio", "Power of the boiler over the largest hourly load.", "1", "r"),
        ),
        formulas=(
            "N = k·Σq_i/(n_1·η)",
            "W = N·n_1",
            "Q_s = k·Σq_i",
            "Q_c = Q_s/η_s",
        ),
        assumptions=(
            "The boiler runs only in the valley hours, at its full power, as full storage asks.",
            "The store carries the whole load of the cycle, so the boiler does not run beside it.",
            "The loss factor covers the heat the store and the pipes lose over the cycle.",
        ),
        limitations=(
            (
                "Full storage is what the clause asks for an electric boiler, because the code for energy saving does "
                "not let it run in the peak and the flat hours. A boiler that is also allowed to run by day needs "
                "less power, but that is another case."
            ),
            (
                "The capacity of the store here is the heat it has to give out. The volume of the store follows from "
                "the medium and the temperatures it works between."
            ),
            (
                "The efficiency of an electric boiler is near 1 by its nature; the clause sets 0.97 as the least. The "
                "real losses of the system sit in the store and the pipes, which the loss factor covers."
            ),
            "The hours of the valley period belong to the local tariff and are an input.",
        ),
        sources=(JGJ_158_SYSTEM,),
        related=(
            "mechanical/N-8403",
            "mechanical/N-8407",
            "mechanical/N-8402",
            "mechanical/N-7001",
        ),
        formula=_formula,
    )
)
