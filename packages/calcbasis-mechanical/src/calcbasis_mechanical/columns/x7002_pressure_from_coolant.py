"""mechanical/X-7002 — column pressure from the coolant."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._antoine import ANTOINE, BASIS, constants
from ._common import fraction, own, positive, temperature
from ._flash import boiling_range, bubble_pressure, components, dew_pressure

CALC_ID = "mechanical/X-7002"


TOWER = own(
    "Condensing pressure of a mixture",
    "Derived from Raoult's law with activity coefficients at the temperature that the coolant allows.",
)


def _formula(v, ctx):
    parts = components(CALC_ID, v)
    find = bubble_pressure if v["condenser"] == "total" else dew_pressure
    t = v["coolant_inlet"] + v["coolant_rise"] + v["approach"]
    pressure = find(parts, t)
    if pressure < 101.325:
        ctx.warn(
            "vacuum", "The column would work below atmospheric pressure: air leaks in, and a vacuum pump is needed."
        )
    if pressure > 1000.0:
        ctx.warn("high_pressure", "Above about 10 bar the vapour is no ideal gas: use an equation of state.")
    return {
        "product_temperature": t,
        "condenser_pressure": pressure,
        "column_pressure": pressure + v["condenser_loss"],
        "vapor_temperature": boiling_range(parts, pressure)[1],
        "pressure_rise": find(parts, t + 0.5) - find(parts, t - 0.5),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Column pressure that a coolant allows, from the bubble or dew point of the top product",
        version="1.0.0",
        summary=(
            "Pressure at the top condenser at which the overhead product condenses with the coolant at hand, with "
            "the temperatures in the condenser and how much the pressure follows the coolant from winter to "
            "summer."
        ),
        keywords=(
            "choose distillation column pressure",
            "condenser pressure from cooling water temperature",
            "column pressure cooling water",
            "overhead condensing pressure",
            "air cooled condenser pressure",
            "summer winter column pressure",
            "精馏塔操作压力选择",
            "塔压确定",
            "冷凝器压力",
            "由冷却水温度定塔压",
            "塔顶冷凝压力",
            "空冷器塔压",
        ),
        inputs=(
            Param(
                "components",
                "The components of the mixture.",
                kind="table",
                min_rows=2,
                max_rows=8,
                fields=(
                    fraction("fraction", "Mole fraction in the overhead product.", "z_i"),
                    *constants(),
                    positive(
                        "activity_coefficient",
                        "Activity coefficient in the liquid.",
                        "1",
                        "γ_i",
                        default=1.0,
                        default_reason="ideal liquid (Raoult)",
                    ),
                ),
            ),
            *BASIS,
            Param(
                "condenser",
                "Total: the product leaves as liquid at its bubble point. Partial: it leaves as vapour at its dew point.",
                kind="choice",
                choices=("total", "partial"),
                default="total",
                default_reason="liquid distillate",
            ),
            temperature("coolant_inlet", "Temperature of the coolant at the inlet.", "t_C"),
            Param("coolant_rise", "Rise of the temperature of the coolant.", unit="K", symbol="Δt_W", hard_min=0.0),
            positive("approach", "Product at the outlet of the condenser less coolant at its outlet.", "K", "Δt_a"),
            Param(
                "condenser_loss",
                "Pressure drop from the column top through the condenser.",
                unit="kPa",
                symbol="Δp",
                hard_min=0.0,
                default=0.0,
                default_reason="no pressure drop",
            ),
        ),
        outputs=(
            Output("product_temperature", "Temperature of the product at the outlet of the condenser.", "degC", "t_p"),
            Output("condenser_pressure", "Absolute pressure in the condenser.", "kPa", "P_c"),
            Output("column_pressure", "Absolute pressure at the top of the column.", "kPa", "P_t"),
            Output(
                "vapor_temperature",
                "Dew point of the overhead product at the pressure of the condenser.",
                "degC",
                "t_d",
            ),
            Output(
                "pressure_rise", "Rise of the pressure in the condenser per kelvin of warmer coolant.", "kPa/K", "P_K"
            ),
        ),
        formulas=(
            "t_p = t_C + Δt_W + Δt_a",
            "log p_i = A_i − B_i/(T + C_i)",
            "total: P_c = Σ x_i·γ_i·p_i(t_p); partial: P_c = 1/Σ [y_i/(γ_i·p_i(t_p))]",
            "P_t = P_c + Δp",
            "P_K = P_c(t_p + 0.5 K) − P_c(t_p − 0.5 K)",
            "Σ z_i·P_c/[γ_i·p_i(t_d)] = 1",
        ),
        assumptions=(
            ("The approach is counted between the outlets of both streams, which is on the safe side in counterflow."),
            "No gas that does not condense is present; the vapour is an ideal gas.",
            "The activity coefficients are constants that you give; without them the liquid is ideal.",
        ),
        limitations=(
            (
                "Take the hottest coolant of the year for the design, and check the flooding of the column for the "
                "lowest pressure in winter."
            ),
            (
                "A higher pressure also raises the temperature of the bottoms: check the steam at hand and the "
                "stability of the product."
            ),
            "Traces of light components raise the pressure of a total condenser much: include them in the table.",
        ),
        sources=(
            TOWER,
            ANTOINE,
        ),
        related=(
            "mechanical/X-1401",
            "mechanical/X-7001",
            "mechanical/X-1403",
            "mechanical/S-2308",
        ),
        formula=_formula,
    )
)
