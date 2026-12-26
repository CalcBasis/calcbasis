"""mechanical/N-4001 — heat release of a design fire."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_51251, NISTIR_5516, missing, scope_error
from ._smoke import CONVECTIVE

CALC_ID = "mechanical/N-4001"


GROWTH = {"slow": 0.00278, "medium": 0.011, "fast": 0.044, "ultra_fast": 0.178}  # table 4.6.10
STEADY = {  # table 4.6.7, MW without and with sprinklers
    "office_school_hotel_corridor": (6.0, 1.5),
    "shop_exhibition": (10.0, 3.0),
    "other_public": (8.0, 2.5),
    "garage": (3.0, 1.5),
    "factory": (8.0, 2.5),
    "warehouse": (20.0, 4.0),
}


def _formula(v, ctx):
    alpha, time, kind = v["growth_factor"], v["time"], v["building"]
    if v["growth"] == "own":
        if alpha is None:
            raise missing(CALC_ID, "the own growth factor is missing.", "Give growth_factor in kW/s².")
    elif alpha is not None:
        raise scope_error(CALC_ID, "a growth factor and a class of growth are both given.", "Set growth to own.")
    else:
        alpha = GROWTH[v["growth"]]
    if time is None and kind == "none":
        raise missing(CALC_ID, "neither a time nor a kind of building is given.", "Give one of them or both.")
    out = {}
    least = grown = 0.0
    if kind != "none":
        sprinklers = v["sprinklers"] == "yes"
        if sprinklers and v["clear_height"] is not None and v["clear_height"] > 8.0:
            sprinklers = False
            ctx.warn("sprinklers_too_high", "The space is higher than 8 m, so the value without sprinklers is used.")
        least = out["steady_minimum"] = 1000.0 * STEADY[kind][sprinklers]
    if time is not None:
        grown = out["growing"] = alpha * time**2
    design = max(least, grown)
    if design <= 0.0:
        raise scope_error(CALC_ID, "the fire has not begun to burn.", "Give a time above 0.")
    return {
        "heat_release": design,
        "convective": v["convective_fraction"] * design,
        "time_to_design": math.sqrt(design / alpha),
        "growth_time": math.sqrt(1055.0 / alpha),
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Heat release rate of a design fire: t² growth and steady values (GB 51251)",
        version="1.0.0",
        summary=(
            "Heat release rate of a fire that grows with the square of time, the least value for the kind of "
            "building after table 4.6.7 of GB 51251, the part that rises with the smoke, and the time to reach "
            "it."
        ),
        keywords=(
            "t-squared fire",
            "heat release rate",
            "fire growth coefficient",
            "design fire size",
            "fire growth time",
            "火灾热释放速率",
            "t²火",
            "火灾增长系数",
            "设计火灾规模",
            "稳态热释放速率",
        ),
        inputs=(
            Param(
                "growth",
                "How fast the fire grows: slow (hard wood furniture), medium (cotton and polyester cushions), fast (full mail bags, pallets, foam), ultra_fast (pool fires, light curtains) or own.",
                kind="choice",
                choices=("slow", "medium", "fast", "ultra_fast", "own"),
                default="fast",
                default_reason="common choice for shops and public rooms",
            ),
            Param(
                "growth_factor",
                "Own growth factor in kW/s²; only with growth = own.",
                symbol="α_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=1.0,
                range_reason="ultra fast has 0.178",
                required=False,
            ),
            Param(
                "time",
                "Time since the fire began to grow, for example until the sprinklers hold it.",
                unit="s",
                symbol="t_g",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "building",
                "Kind of space for the least steady value; none to use the growth alone.",
                kind="choice",
                choices=(
                    "none",
                    "office_school_hotel_corridor",
                    "shop_exhibition",
                    "other_public",
                    "garage",
                    "factory",
                    "warehouse",
                ),
                default="none",
                default_reason="growth alone",
            ),
            Param(
                "sprinklers",
                "Whether automatic sprinklers protect the space.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="safe side",
            ),
            Param(
                "clear_height",
                "Clear height of the space. Above 8 m ordinary sprinklers do not count.",
                unit="m",
                symbol="H_n",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            CONVECTIVE,
        ),
        outputs=(
            Output("heat_release", "Design heat release rate.", "kW", "Q"),
            Output("growing", "Heat release of the growing fire at the given time.", "kW", "Q_g"),
            Output("steady_minimum", "Least value for the kind of space.", "kW", "Q_m"),
            Output("convective", "Part that rises with the smoke.", "kW", "Q_c"),
            Output("time_to_design", "Time in which the growing fire reaches the design value.", "s", "t_d"),
            Output("growth_time", "Time to reach 1055 kW, the usual measure of the growth.", "s", "t_1"),
        ),
        formulas=(
            "Q_g = α_g·t_g²",
            "Q = max(Q_g, Q_m)",
            "Q_c = χ_c·Q",
            "t_d = √(Q/α_g)",
            "t_1 = √(1055/α_g)",
        ),
        assumptions=(
            "The fire grows with the square of time until it reaches the design value and then burns steadily.",
            "The growth factors are 0.00278, 0.011, 0.044 and 0.178 kW/s² (table 4.6.10).",
        ),
        limitations=(
            "A fire without enough air or fuel stays below these values; one without control can go above.",
            (
                "Sprinklers above 8 m of height count only if they are designed for high spaces. Then leave out the "
                "clear height."
            ),
        ),
        sources=(
            GB_51251,
            NISTIR_5516,
        ),
        related=(
            "mechanical/N-4002",
            "mechanical/N-4102",
        ),
        formula=_formula,
    )
)
