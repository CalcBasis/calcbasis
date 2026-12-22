"""mechanical/S-7009 — volume and number of batch vessels."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS, positive, share

CALC_ID = "mechanical/S-7009"


def _formula(v, ctx):
    if (v["vessel_volume"] is None) == (v["vessel_count"] is None):
        raise CalcError(
            "missing_input" if v["vessel_count"] is None else "invalid_value",
            f"{CALC_ID}: give either vessel_volume or vessel_count.",
            hint="With one of them the calculation finds the other.",
        )
    cycle = v["process_time"] + v["idle_time"]
    # volume that is under way at any time
    working = v["product_volume"] / v["operating_time"] * cycle
    if v["vessel_volume"] is not None:
        volume = v["vessel_volume"]
        count = math.ceil(working / (volume * v["fill_share"]) * (1.0 - 1e-9))
    else:
        count = v["vessel_count"]
        volume = working / (count * v["fill_share"])
    batch = volume * v["fill_share"]
    return {
        "vessel_volume_needed": volume,
        "vessels": count,
        "batch_volume": batch,
        "batches": v["product_volume"] / batch,
        "cycle_time": cycle,
        "load_share": working / (count * batch),
        "capacity": count * batch * v["operating_time"] / cycle,
        "batch_interval": cycle / count,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Batch vessels: volume and number",
        version="1.0.0",
        summary=(
            "Volume of batch reactors, mixing or day tanks for a daily amount, or the number of vessels of a "
            "given size, from the time per batch and how far the vessel may be filled. With the load and the time "
            "between two batches."
        ),
        keywords=(
            "batch reactor volume",
            "number of batch vessels",
            "reactor fill level",
            "day tank volume",
            "batch tank sizing",
            "batch cycle time",
            "反应釜容积",
            "装料系数",
            "反应釜台数",
            "配料罐容积",
            "日用罐容积",
            "间歇反应釜",
        ),
        inputs=(
            positive(
                "product_volume", "Volume to be processed in the operating time, for example per day.", "m**3", "V_d"
            ),
            positive(
                "operating_time",
                "Operating time for this volume, for example 24 h.",
                "h",
                "t_o",
                required=False,
                default=24.0,
                default_reason="amount per day, work around the clock",
            ),
            positive("process_time", "Time for reaction, mixing or use of one batch.", "h", "t_r"),
            Param(
                "idle_time",
                "Time for filling, heating, emptying and cleaning per batch.",
                unit="h",
                symbol="t_i",
                required=False,
                default=0.0,
                default_reason="included in the process time",
                hard_min=0.0,
            ),
            share(
                "fill_share",
                "Liquid volume over the volume of the vessel. Lower for foaming or boiling contents.",
                "x_f",
            ),
            positive(
                "vessel_volume", "Volume of one vessel. Give this or vessel_count.", "m**3", "V_g", required=False
            ),
            Param(
                "vessel_count",
                "Number of vessels. Give this or vessel_volume.",
                unit="1",
                symbol="n_g",
                whole=True,
                required=False,
                hard_min=1,
                hard_max=1000,
            ),
        ),
        outputs=(
            Output("vessel_volume_needed", "Volume of one vessel.", "m**3", "V"),
            Output("vessels", "Number of vessels.", "1", "n"),
            Output("batch_volume", "Volume of one batch.", "m**3", "V_b"),
            Output("batches", "Batches in the operating time.", "1", "n_b"),
            Output("cycle_time", "Time from batch to batch in one vessel.", "h", "t_c"),
            Output("load_share", "Use of the vessels.", "1", "x_u"),
            Output("capacity", "Most that the vessels can process in the operating time.", "m**3", "V_m"),
            Output("batch_interval", "Time between two batches at full use.", "h", "Δt"),
        ),
        formulas=(
            "t_c = t_r + t_i, V_w = V_d·t_c/t_o",
            "n = V_w/(x_f·V_g) rounded up, V = V_g",
            "or V = V_w/(n·x_f) with n = n_g",
            "V_b = x_f·V, n_b = V_d/V_b",
            "x_u = V_w/(n·V_b), V_m = n·V_b·t_o/t_c, Δt = t_c/n",
        ),
        assumptions=(("The batches are staggered evenly, and the volume of the contents does not change."),),
        limitations=(
            (
                "The number of batches is an average and need not be whole; at the start and at the end of a week "
                "time is lost."
            ),
            ("How far a vessel may be filled depends on foam, boiling and the agitator. There is no general value."),
            ("Take the next standard size above the volume; the load share then shows the reserve."),
        ),
        sources=(MECHANICS,),
        related=(
            "mechanical/S-1103",
            "mechanical/S-7001",
            "mechanical/S-5005",
        ),
        formula=_formula,
    )
)
