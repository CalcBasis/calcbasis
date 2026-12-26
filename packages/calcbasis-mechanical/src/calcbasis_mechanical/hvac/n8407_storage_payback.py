"""mechanical/N-8407 — running cost and payback of a storage system."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own

CALC_ID = "mechanical/N-8407"


def _formula(v, ctx):
    night = v["shifted_cold"] / v["night_cop"]
    day = v["shifted_cold"] / v["day_cop"]
    daily = day * v["peak_price"] - night * v["valley_price"]
    yearly = v["days"] * daily + v["demand_saving"] - v["extra_maintenance"]
    out = {
        "night_electricity": night,
        "day_electricity": day,
        "extra_electricity": night - day,
        "daily_saving": daily,
        "yearly_saving": yearly,
        "price_ratio": v["peak_price"] / v["valley_price"],
        "break_even_ratio": v["day_cop"] / v["night_cop"],
        "yearly_extra_electricity": v["days"] * (night - day),
        "saving_share": daily / (day * v["peak_price"]) if day * v["peak_price"] > 0.0 else 0.0,
    }
    if daily <= 0.0:
        ctx.warn(
            "no_saving",
            "At these prices the shift saves nothing: the price ratio is below the ratio of the two coefficients of performance.",
        )
    if v["extra_investment"] > 0.0:
        if yearly <= 0.0:
            ctx.warn("never_pays", "The yearly saving is zero or less, so the extra investment never pays itself back.")
        else:
            out["payback"] = v["extra_investment"] / yearly
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cool storage: the electricity bill it saves and the simple payback of the extra investment",
        version="1.0.0",
        summary=(
            "What a cool or heat storage system saves on the electricity bill under a tariff with peak, flat and "
            "valley prices, with the electricity that moves to the night, the machine that works less well while "
            "it charges, the yearly saving and the simple payback of the extra investment."
        ),
        keywords=(
            "cool storage running cost",
            "time of use tariff",
            "peak and valley price",
            "payback of ice storage",
            "electricity bill saving",
            "分时电价",
            "蓄冷运行费用",
            "峰谷电价",
            "投资回收期",
            "移峰填谷",
        ),
        inputs=(
            Param(
                "shifted_cold",
                "Cold or heat that moves from the peak hours to the valley hours on a design day.",
                unit="kW*h",
                symbol="Q_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "day_cop",
                "Coefficient of performance of the machine in the hours the cold would have been made in.",
                symbol="COP_d",
                hard_min=0.1,
                hard_max=30.0,
                default=5.0,
                default_reason="a water cooled chiller at its rating",
            ),
            Param(
                "night_cop",
                "Coefficient of performance of the machine while it charges the store. An ice making machine works at a lower evaporating temperature and gives less.",
                symbol="COP_n",
                hard_min=0.1,
                hard_max=30.0,
                default=3.3,
                default_reason="a double condition chiller while it makes ice",
            ),
            Param(
                "peak_price",
                "Price of electricity in the hours the cold would have been made in.",
                unit="1/(kW*h)",
                symbol="p_p",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "valley_price",
                "Price of electricity in the valley hours.",
                unit="1/(kW*h)",
                symbol="p_v",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "days",
                "Days a year the system shifts this much.",
                unit="1",
                symbol="n_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=366.0,
                default=120.0,
                default_reason="a cooling season of about four months",
            ),
            Param(
                "extra_investment",
                "What the store, its pumps and its controls cost over the plant without them.",
                unit="1",
                symbol="I",
                hard_min=0.0,
                default=0.0,
                default_reason="only the running cost is asked for",
            ),
            Param(
                "extra_maintenance",
                "What the store costs to keep each year, over the plant without it.",
                unit="1/a",
                symbol="M",
                hard_min=0.0,
                default=0.0,
                default_reason="no extra maintenance",
            ),
            Param(
                "demand_saving",
                "What the smaller connected load saves each year, where the tariff charges for it.",
                unit="1/a",
                symbol="S_d",
                hard_min=0.0,
                default=0.0,
                default_reason="no charge for the connected load",
            ),
        ),
        outputs=(
            Output("night_electricity", "Electricity the machine takes at night for the shifted cold.", "kW*h", "W_n"),
            Output("day_electricity", "Electricity it would have taken by day for the same cold.", "kW*h", "W_d"),
            Output(
                "extra_electricity",
                "Electricity the shift adds, because the machine works less well at night.",
                "kW*h",
                "ΔW",
            ),
            Output("daily_saving", "What the shift saves on a day.", "1", "s_d"),
            Output(
                "yearly_saving", "What it saves in a year, with the maintenance and the connected load.", "1/a", "S"
            ),
            Output("payback", "Simple payback of the extra investment.", "a", "T"),
            Output("price_ratio", "Peak price over valley price.", "1", "r_p"),
            Output("break_even_ratio", "Price ratio at which the shift saves nothing.", "1", "r_0"),
            Output("yearly_extra_electricity", "Electricity the shift adds in a year.", "kW*h", "ΔW_y"),
            Output("saving_share", "What it saves over what the same cold would have cost by day.", "1", "x"),
        ),
        formulas=(
            "W_n = Q_s/COP_n, W_d = Q_s/COP_d",
            "s_d = W_d·p_p − W_n·p_v",
            "S = n_d·s_d + S_d − M",
            "T = I/S",
            "r_0 = COP_d/COP_n",
        ),
        assumptions=(
            "The cold that moves is the same cold, so the building gets the same service either way.",
            "The prices are the prices of the hours the electricity is really taken in.",
            (
                "The machines, the pumps and the tower are the same size in both cases, apart from what the extra "
                "investment covers."
            ),
        ),
        limitations=(
            (
                "This is a simple payback: it holds no interest, no inflation and no rise of the electricity price, "
                "and the standard asks for an optimisation over the whole cycle instead."
            ),
            (
                "The pumps and the tower of the store also take electricity, which is not in the two coefficients of "
                "performance. Where they matter, lower the coefficient of performance of the night accordingly."
            ),
            (
                "The shift pays only when the price ratio is above the ratio of the two coefficients of performance. "
                "Below it, storage costs more to run however large it is."
            ),
            (
                "The saving on the connected load and on the capacity charge differs widely between tariffs, so it "
                "has to be given as a number."
            ),
        ),
        sources=(
            own(
                "Running cost and simple payback of a storage system",
                "Balance of the electricity of the two periods with the coefficients of performance of the machine in each, and the investment divided by the yearly saving.",
            ),
        ),
        related=(
            "mechanical/N-8403",
            "mechanical/N-8401",
            "mechanical/N-8406",
            "mechanical/N-8309",
        ),
        formula=_formula,
    )
)
