"""mechanical/N-8401 — size of ice storage."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50736_COLD, JGJ_158, missing, scope_error

CALC_ID = "mechanical/N-8401"


def _formula(v, ctx):
    loads = [row["load"] for row in v["hours_of_day"]]
    day, peak, night = sum(loads), max(loads), v["ice_hours"] * v["ice_factor"]
    if day <= 0.0:
        raise scope_error(CALC_ID, "there is no load to store for.", "Give the load of each hour.")
    if v["strategy"] == "full":
        chiller, discharge = day / night, peak
    else:
        if v["day_hours"] is None:
            raise missing(CALC_ID, "partial storage needs the hours by day.", "Give day_hours.")
        if v["day_hours"] + v["ice_hours"] > 24.0:
            raise scope_error(CALC_ID, "the day has 24 hours.", "Lower day_hours or ice_hours.")
        chiller = day / (v["day_hours"] + night)
        discharge = max(0.0, peak - chiller)
        if sum(1 for q in loads if q >= chiller * (1.0 - 1e-9)) < v["day_hours"] - 1e-9:
            ctx.warn(
                "chiller_not_full",
                "In some of the hours by day the load is below the chiller capacity. Check the balance hour by hour.",
            )
    storage = night * chiller
    if v["discharge_rate"] is not None and v["discharge_rate"] * storage < discharge * (1.0 - 1e-9):
        storage = discharge / v["discharge_rate"]
        chiller = storage / night
        ctx.warn("discharge_rules", "The discharge rate rules: store and chiller are larger than the daily load needs.")
    return {
        "storage": storage,
        "nominal_storage": v["loss_factor"] * storage,
        "chiller_capacity": chiller,
        "ice_capacity": v["ice_factor"] * chiller,
        "daily_load": day,
        "peak_load": peak,
        "chiller_share": chiller / peak,
        "storage_share": min(1.0, storage / day),
        "largest_discharge": discharge,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Ice storage: storage and chiller capacity for full and partial storage (GB 50736)",
        version="1.0.0",
        summary=(
            "Capacity of the ice store and of the chiller of an air conditioning plant with ice storage, for full "
            "storage or for partial storage with the chiller running day and night, with the check of the "
            "discharge rate."
        ),
        keywords=(
            "ice storage",
            "thermal energy storage",
            "partial storage",
            "full storage",
            "dual duty chiller",
            "load leveling",
            "冰蓄冷",
            "蓄冰装置容量",
            "双工况制冷机",
            "部分负荷蓄冰",
            "全负荷蓄冰",
            "融冰速率",
        ),
        inputs=(
            Param(
                "hours_of_day",
                "Cooling load of each hour in which the building is cooled, one row per hour.",
                kind="table",
                min_rows=1,
                max_rows=24,
                fields=(Param("load", "Mean load of the hour.", unit="kW", symbol="q_i", hard_min=0.0),),
            ),
            Param(
                "strategy",
                "partial: the chiller also runs by day, evenly. full: the store carries the whole day.",
                kind="choice",
                choices=("partial", "full"),
                default="partial",
                default_reason="smallest plant",
            ),
            Param(
                "ice_hours", "Hours of ice making in the night.", unit="h", symbol="n_1", hard_min=1.0, hard_max=16.0
            ),
            Param(
                "day_hours",
                "Hours in which the chiller runs by day at air conditioning conditions, for partial storage.",
                unit="h",
                symbol="n_2",
                hard_min=0.0,
                hard_max=23.0,
                required=False,
            ),
            Param(
                "ice_factor",
                "Capacity of the chiller when it makes ice over that at air conditioning conditions.",
                symbol="c_f",
                hard_min=0.3,
                hard_max=1.0,
                soft_min=0.60,
                soft_max=0.80,
                range_reason="annex J of GB 50736: 0.60 to 0.65 for piston, 0.64 to 0.70 for screw, 0.62 to 0.66 and 0.72 to 0.80 for centrifugal chillers",
                default=0.65,
                default_reason="screw chiller, annex J of GB 50736",
            ),
            Param(
                "loss_factor",
                "Nominal over useful capacity of the store.",
                symbol="ε",
                hard_min=1.0,
                hard_max=1.5,
                default=1.05,
                default_reason="JGJ 158 gives 1.03 to 1.05",
            ),
            Param(
                "discharge_rate",
                "Largest share of the useful capacity that the store can give in one hour.",
                symbol="η_max",
                hard_min=0.02,
                hard_max=1.0,
                required=False,
            ),
        ),
        outputs=(
            Output("storage", "Useful capacity of the store.", "kWh", "Q_s"),
            Output("nominal_storage", "Nominal capacity of the store.", "kWh", "Q_so"),
            Output("chiller_capacity", "Capacity of the chiller at air conditioning conditions.", "kW", "q_c"),
            Output("ice_capacity", "Capacity of the chiller when it makes ice.", "kW", "q_ice"),
            Output("daily_load", "Cooling load of the day.", "kWh", "Q_day"),
            Output("peak_load", "Largest load of an hour.", "kW", "q_p"),
            Output("chiller_share", "Chiller over the peak load.", "1", "s_c"),
            Output("storage_share", "Share of the store in the load of the day.", "1", "s_s"),
            Output("largest_discharge", "Largest output that the store must give.", "kW", "q_d"),
        ),
        formulas=(
            "Q_day = Σ q_i·1 h, q_p = max q_i",
            "full: q_c = Q_day/(n_1·c_f), q_d = q_p",
            "partial: q_c = Q_day/(n_2 + n_1·c_f), q_d = q_p − q_c",
            "Q_s = n_1·c_f·q_c",
            "if η_max·Q_s < q_d·1 h: Q_s = q_d·1 h/η_max, q_c = Q_s/(n_1·c_f)",
            "Q_so = ε·Q_s",
            "q_ice = c_f·q_c",
            "s_c = q_c/q_p",
            "s_s = min(Q_s/Q_day, 1)",
        ),
        assumptions=(
            "The store is filled each night and used each day.",
            "For partial storage the chiller gives its full capacity in all n_2 hours.",
            (
                "When the discharge rate rules, the output q_d is that before the store was enlarged, as in the code. "
                "It is on the safe side."
            ),
        ),
        limitations=(
            (
                "Hours of the day with less load than the chiller gives are pointed out, because the chiller cannot "
                "run fully then and the store gets too small."
            ),
            "A load in the night, while ice is made, needs its own chiller or more capacity.",
            "Pumps, tanks and heat exchangers are not sized. The loss of stores in the open can be larger.",
            "The factor c_f falls with the evaporating temperature. Take it from the data of the maker.",
        ),
        sources=(
            GB_50736_COLD,
            JGJ_158,
        ),
        related=(
            "mechanical/N-8402",
            "mechanical/N-8309",
        ),
        formula=_formula,
    )
)
