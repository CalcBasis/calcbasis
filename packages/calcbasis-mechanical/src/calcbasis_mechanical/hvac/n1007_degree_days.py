"""mechanical/N-1007 — degree days and balance point."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_LOADS, missing, own, scope_error

CALC_ID = "mechanical/N-1007"


def _formula(v, ctx):
    rows, loss, room = v["periods"], v["loss_coefficient"], v["room_temperature"]

    def below(base):
        return sum(r["days"] * max(base - r["mean_temperature"], 0.0) for r in rows)

    days = sum(r["days"] for r in rows)
    out = {
        "heating_degree_days": below(v["heating_base"]),
        "cooling_degree_days": sum(r["days"] * max(r["mean_temperature"] - v["cooling_base"], 0.0) for r in rows),
        "total_days": days,
    }
    if days > 366.0:
        ctx.warn("more_than_a_year", "The periods cover more than a year.")
    if (loss is None) != (room is None):
        raise missing(CALC_ID, "the balance point needs the loss and the room temperature.", "Give both or none.")
    if loss is not None:
        balance = room - 1000.0 * v["gains"] / loss
        if balance < -100.0:
            raise scope_error(CALC_ID, "the gains cover the losses at any temperature.", "No heating is needed.")
        out["balance_point"] = balance
        out["balance_degree_days"] = below(balance)
        out["energy"] = 0.024 * loss * out["balance_degree_days"] / v["efficiency"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Degree days, balance point and heat for a heating season",
        version="1.0.0",
        summary=(
            "Heating and cooling degree days from mean temperatures, the outdoor temperature at which gains cover "
            "the losses of a building, and the heat that the building needs over the season."
        ),
        keywords=(
            "heating degree days",
            "cooling degree days",
            "HDD18",
            "CDD26",
            "balance point temperature",
            "annual heating energy",
            "供暖度日数",
            "空调度日数",
            "平衡点温度",
            "供暖能耗估算",
            "采暖季耗热量",
        ),
        inputs=(
            Param(
                "periods",
                "Days or months with their mean outdoor temperature.",
                kind="table",
                min_rows=1,
                max_rows=400,
                fields=(
                    Param(
                        "days", "Number of days.", symbol="d_j", hard_min=0.0, hard_min_exclusive=True, hard_max=366.0
                    ),
                    Param(
                        "mean_temperature",
                        "Mean outdoor temperature.",
                        unit="degC",
                        symbol="t_m",
                        hard_min=-70.0,
                        hard_max=60.0,
                    ),
                ),
            ),
            Param(
                "heating_base",
                "Base temperature for heating degree days.",
                unit="degC",
                symbol="t_h",
                hard_min=-20.0,
                hard_max=40.0,
                default=18.0,
                default_reason="base of HDD18 in Chinese codes",
            ),
            Param(
                "cooling_base",
                "Base temperature for cooling degree days.",
                unit="degC",
                symbol="t_c",
                hard_min=-20.0,
                hard_max=50.0,
                default=26.0,
                default_reason="base of CDD26 in Chinese codes",
            ),
            Param(
                "loss_coefficient",
                "Heat loss of the building per kelvin, walls and air change together.",
                unit="W/K",
                symbol="H_t",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "room_temperature",
                "Temperature indoors.",
                unit="degC",
                symbol="t_n",
                hard_min=0.0,
                hard_max=40.0,
                required=False,
            ),
            Param(
                "gains",
                "Mean heat gain from sun, persons and machines.",
                unit="kW",
                symbol="Q_g",
                hard_min=0.0,
                default=0.0,
                default_reason="no gains",
            ),
            Param(
                "efficiency",
                "Efficiency of the heating, from fuel or electricity to the room; above 1 for a heat pump.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
                default=1.0,
                default_reason="heat into the rooms",
            ),
        ),
        outputs=(
            Output("heating_degree_days", "Heating degree days for the base temperature, in K·d.", "1", "D_h"),
            Output("cooling_degree_days", "Cooling degree days for the base temperature, in K·d.", "1", "D_c"),
            Output("balance_point", "Outdoor temperature at which the gains cover the losses.", "degC", "t_b"),
            Output("balance_degree_days", "Heating degree days below the balance point, in K·d.", "1", "D_b"),
            Output("energy", "Energy for the heating.", "kW*h", "E_h"),
            Output("total_days", "Days covered.", "1", "d_t"),
        ),
        formulas=(
            "D_h = Σ d_j·max(t_h − t_m, 0)",
            "D_c = Σ d_j·max(t_m − t_c, 0)",
            "t_b = t_n − 1000·Q_g/H_t",
            "D_b = Σ d_j·max(t_b − t_m, 0)",
            "E_h = 24·H_t·D_b/(1000·η)",
            "d_t = Σ d_j",
        ),
        assumptions=(
            (
                "The loss grows with the difference between indoors and outdoors; gains and room temperature are the "
                "same all season."
            ),
            "All days in a period have its mean temperature.",
        ),
        limitations=(
            (
                "Monthly means miss the cold days of mild months and the warm days of cool ones. Use daily means near "
                "the base temperature."
            ),
            "Gains above the losses are lost, not stored.",
            "An estimate of the energy of a season, not of the size of the heating: see mechanical/N-2001.",
        ),
        sources=(
            NPTEL_LOADS,
            own(
                "Degree days",
                "Definition: sum over the days of the difference between a base temperature and the mean of the day.",
            ),
        ),
        related=(
            "mechanical/N-2001",
            "mechanical/H-9005",
        ),
        formula=_formula,
    )
)
