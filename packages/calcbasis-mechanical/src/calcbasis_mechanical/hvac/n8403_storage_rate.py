"""mechanical/N-8403 — storage rate of a thermal storage system."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import JGJ_158_SYSTEM

CALC_ID = "mechanical/N-8403"


def _formula(v, ctx):
    rows = v["loads"]
    total = sum(row["load"] for row in rows)
    peak = sum(row["load"] for row in rows if row["peak"] >= 0.5)
    stored = v["stored_capacity"]
    if stored > total:
        ctx.warn("larger_than_load", "The store holds more than the load of the whole cycle.")
    out = {
        "storage_rate": stored / total,
        "total_load": total,
        "peak_load": peak,
        "machine_load": max(0.0, total - stored),
        "hours": float(len(rows)),
        "largest_hour": max(row["load"] for row in rows),
        "mean_hour": total / len(rows),
        "full_storage": 1.0 if stored >= total else 0.0,
    }
    if peak > 0.0:
        out["peak_cover"] = min(stored, peak) / peak
    if v["machine_capacity"] is not None:
        release = [row for row in rows if row["peak"] >= 0.5] or rows
        out["shortfall"] = max(0.0, sum(max(0.0, row["load"] - v["machine_capacity"]) for row in release) - stored)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Storage rate of a cool or heat storage system over its cycle (JGJ 158)",
        version="1.0.0",
        summary=(
            "Storage rate of a cool or heat storage system after clause 3.1.8 of JGJ 158: the useful capacity of "
            "the store over the load of the whole storage and release cycle, with the load the store carries, the "
            "load left to the machines and the share of the peak hours that is covered."
        ),
        keywords=(
            "storage rate",
            "蓄能率",
            "cool storage",
            "ice storage share",
            "partial storage",
            "full storage",
            "load shifting",
            "蓄冷率",
            "蓄冰率",
            "部分负荷蓄冷",
            "全负荷蓄冷",
            "移峰电量",
        ),
        inputs=(
            Param(
                "stored_capacity",
                "Useful capacity of the store over the cycle: the cold or heat it really gives out.",
                unit="kW*h",
                symbol="Q_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "loads",
                "Load of the building for each hour of the storage and release cycle.",
                kind="table",
                min_rows=1,
                max_rows=48,
                fields=(
                    Param(
                        "load",
                        "Load of the building in this hour.",
                        unit="kW*h",
                        symbol="q_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "peak",
                        "1 when this hour falls in the peak price period, 0 when it does not.",
                        symbol="k_i",
                        hard_min=0.0,
                        hard_max=1.0,
                        whole=True,
                        default=0.0,
                        default_reason="not a peak hour",
                    ),
                ),
            ),
            Param(
                "machine_capacity",
                "Cooling or heating the machines can give in one hour while they release the store, to check the hours of the cycle.",
                unit="kW",
                symbol="Q_m",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output(
                "storage_rate", "Storage rate: the share of the load of the cycle that the store carries.", "1", "SR"
            ),
            Output("total_load", "Load of the whole cycle.", "kW*h", "Σq"),
            Output("peak_load", "Load of the hours in the peak price period.", "kW*h", "q_p"),
            Output("machine_load", "Load the machines have to carry beside the store.", "kW*h", "q_m"),
            Output("peak_cover", "Share of the load of the peak hours that the store can carry.", "1", "c_p"),
            Output("hours", "Hours in the cycle.", "1", "n"),
            Output("largest_hour", "Largest load of one hour.", "kW*h", "q_1"),
            Output("mean_hour", "Mean load of one hour.", "kW*h", "q_a"),
            Output(
                "full_storage",
                "1 when the store carries the whole load of the cycle, 0 when the machines have to run as well.",
                "1",
                "k_f",
            ),
            Output(
                "shortfall",
                "Load the machines cannot carry while the store is released, when their capacity is given.",
                "kW*h",
                "q_x",
            ),
        ),
        formulas=(
            "SR = Q_s/Σq_i",
            "q_m = Σq_i − Q_s",
            "c_p = min(Q_s, q_p)/q_p",
        ),
        assumptions=(
            (
                "The useful capacity of the store is what it gives out, so the losses of the store are already taken "
                "off."
            ),
            ("Every hour of the cycle is listed, and the loads are the loads of the building, not of the machines."),
        ),
        limitations=(
            (
                "The storage rate says nothing by itself about whether the system pays. The best rate follows from "
                "the prices of the hours, the investment and the running cost, which the standard asks you to work "
                "out."
            ),
            (
                "A rate of 1 is full storage: the machines do not run in the peak hours at all. It needs the largest "
                "store and the largest machines at night."
            ),
            "The hours of the peak price period belong to the local tariff, so they are an input here.",
            (
                "Whether the store can really give its capacity out in the hours that are left depends on its release "
                "rate, which clause 3.3.6 asks to be checked hour by hour."
            ),
        ),
        sources=(JGJ_158_SYSTEM,),
        related=(
            "mechanical/N-8401",
            "mechanical/N-8402",
            "mechanical/N-8404",
            "mechanical/N-8407",
        ),
        formula=_formula,
    )
)
