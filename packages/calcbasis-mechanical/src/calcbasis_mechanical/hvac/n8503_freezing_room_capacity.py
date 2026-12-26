"""mechanical/N-8503 — goods a chilling or freezing room works through."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GB_50072_CAPACITY

CALC_ID = "mechanical/N-8503"


def _formula(v, ctx):
    cycles = 24.0 / v["cycle_hours"]
    if v["method"] == "overhead_rail":
        if v["rail_length"] is None or v["load_per_metre"] is None:
            raise CalcError(
                "out_of_scope",
                "The length of the rails and the load each metre carries are needed for a room with overhead rails.",
                hint="Give rail_length and load_per_metre, or choose the shelf method.",
            )
        batch = v["rail_length"] * v["load_per_metre"] / 1000.0
    else:
        if v["positions"] is None or v["position_load"] is None:
            raise CalcError(
                "out_of_scope",
                "The number of positions and what one position holds are needed for a room with shelf freezers.",
                hint="Give positions and position_load, or choose the overhead rail method.",
            )
        batch = v["positions"] * v["position_load"] / 1000.0
    out = {
        "daily_capacity": batch * cycles,
        "batch_load": batch,
        "cycles_per_day": cycles,
    }
    if v["rail_length"] is not None and v["rail_length"] > 0.0 and v["method"] == "overhead_rail":
        out["capacity_per_metre"] = batch * cycles / v["rail_length"]
    if v["cycle_hours"] < 4.0:
        ctx.warn(
            "cycle_very_short",
            "A batch of less than four hours leaves no time to load and empty the room, which clause 6.2.1 "
            "counts inside the hours of the batch.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Goods a chilling or freezing room works through in a day, on overhead rails or on shelf freezers (GB "
            "50072-2010 clause 6.2)"
        ),
        version="1.0.0",
        summary=(
            "Goods a chilling room or a freezing room works through in a day, after clauses 6.2.1 and 6.2.4 of GB "
            "50072-2010: a room with overhead rails holds as much as the length of its rails times the load each "
            "metre of rail carries, and a room with shelf freezers as much as the number of positions times what "
            "one position holds, and both are turned into a daily figure by how many hours one batch takes."
        ),
        keywords=(
            "freezing room capacity",
            "chilling room capacity",
            "overhead rail load",
            "shelf freezer capacity",
            "daily throughput of a cold store",
            "冻结间生产能力",
            "冷却间生产能力",
            "吊轨负荷",
            "搁架冻结",
            "冻结周期",
        ),
        inputs=(
            Param(
                "method",
                "Way the room is loaded. Clause 6.2.1 covers goods hung on overhead rails and clause 6.2.4 covers shelf freezers and the like.",
                kind="choice",
                choices=["overhead_rail", "shelf"],
                default="overhead_rail",
                default_reason="goods hung on overhead rails",
            ),
            Param(
                "rail_length",
                "Length of the overhead rails that carry goods.",
                unit="m",
                symbol="l",
                hard_min=0.0,
                hard_max=10000.0,
                required=False,
            ),
            Param(
                "load_per_metre",
                "Load each metre of rail carries, from table 6.2.2. The table gives 200 to 265 kg for pig carcasses pushed by hand and 170 to 210 kg where they are moved by machine, 195 to 400 kg for half carcasses of beef and 130 to 265 kg for quarters, and 170 to 240 kg for mutton.",
                unit="kg/m",
                symbol="g",
                hard_min=0.0,
                hard_max=2000.0,
                required=False,
            ),
            Param(
                "positions",
                "Positions the shelf freezers hold.",
                unit="1",
                symbol="N",
                hard_min=0.0,
                hard_max=100000.0,
                whole=True,
                required=False,
            ),
            Param(
                "position_load",
                "Goods one position holds.",
                unit="kg",
                symbol="G_g",
                hard_min=0.0,
                hard_max=100000.0,
                required=False,
            ),
            Param(
                "cycle_hours",
                "Hours one batch takes, from the goods going in to their coming out, including the time the room is loaded and emptied.",
                unit="h",
                symbol="τ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=240.0,
                default=24.0,
                default_reason="a batch that takes a whole day",
            ),
        ),
        outputs=(
            Output("daily_capacity", "Goods the room works through in a day.", "t/d", "G_d"),
            Output("batch_load", "Goods one batch holds.", "t", "G_b"),
            Output("cycles_per_day", "Batches the room does in a day.", "1/d", "n_c"),
            Output("capacity_per_metre", "Daily capacity for each m of rail.", "t/(d*m)", "g_l"),
        ),
        formulas=(
            "G_d = (l·g/1000)·(24/τ) for overhead rails",
            "G_d = (N·G_g/1000)·(24/τ) for shelf freezers",
            "G_b = the load of one batch in t",
        ),
        assumptions=(
            "The room is filled right up each time, which is what the load of the table stands for.",
            "Every batch takes the same hours, including the loading and the emptying.",
            (
                "The rails or the positions given are the ones that really carry goods, not the whole length of rail "
                "in the room."
            ),
        ),
        limitations=(
            (
                "This is the edition of 2010, which the edition of 2021 replaces. It is here for reference only, and "
                "a room being designed now follows the newer edition."
            ),
            (
                "The hours one batch takes come from the goods, their size and the temperature of the room, which "
                "clause 6.2.3 and the plant settle. They are not worked out here."
            ),
            (
                "Table 6.2.2 gives ranges, so the load for each metre has to be chosen inside the range for the goods "
                "and the way they are moved."
            ),
            (
                "The refrigeration the room needs for that throughput is another calculation, for which "
                "mechanical/N-8501 can be used."
            ),
        ),
        sources=(GB_50072_CAPACITY,),
        related=(
            "mechanical/N-8502",
            "mechanical/N-8501",
            "mechanical/N-8506",
            "mechanical/N-8504",
        ),
        formula=_formula,
    )
)
