"""mechanical/N-2106 — steady cooling load of heavy walls and inner walls."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50736_LOADS, missing

CALC_ID = "mechanical/N-2106"


def _formula(v, ctx):
    mean, room = v["daily_mean"], v["room_temperature"]
    outer, inner = v["outer_walls"] or (), v["inner_walls"] or ()
    if not outer and not inner:
        raise missing(CALC_ID, "no walls are given.", "Give outer_walls or inner_walls.")
    out, first, second = {}, 0.0, 0.0
    if outer:
        temperatures = [mean + w["absorptance"] * w["mean_sun"] / v["surface_coefficient"] for w in outer]
        out["highest_sol_air"] = max(temperatures)
        first = sum(w["transmittance"] * w["area"] * (t - room) for w, t in zip(outer, temperatures, strict=True))
    for w in inner:
        gap = mean + w["neighbour_excess"] - room
        second += w["transmittance"] * w["area"] * gap
        if gap <= 3.0:
            ctx.warn("small_difference", "A room next door is at most 3 K warmer: the code lets you leave it out.")
    return {**out, "load": first + second, "outer_load": first, "inner_load": second}


register(
    Calculation(
        id=CALC_ID,
        name="Steady cooling load of heavy outer walls and of walls to warmer rooms (GB 50736)",
        version="1.0.0",
        summary=(
            "Cooling load that may be taken as steady after clause 7.2.8 of GB 50736: heavy outer walls by the "
            "mean sol-air temperature of the day, and inner walls, floors and ceilings to rooms that are warmer."
        ),
        keywords=(
            "mean sol-air temperature cooling load",
            "cooling load of partition walls",
            "adjacent room heat gain",
            "heavy wall cooling load",
            "稳态冷负荷",
            "日平均综合温度",
            "邻室传热",
            "内围护结构冷负荷",
            "非轻型外墙",
        ),
        inputs=(
            Param(
                "outer_walls",
                "Heavy outer walls.",
                kind="table",
                min_rows=1,
                max_rows=30,
                required=False,
                fields=(
                    Param(
                        "transmittance",
                        "Heat transfer coefficient (U value).",
                        unit="W/(m**2*K)",
                        symbol="K",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("area", "Area.", unit="m**2", symbol="F", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "absorptance",
                        "Share of the sun that the surface absorbs.",
                        symbol="ρ_s",
                        hard_min=0.0,
                        hard_max=1.0,
                    ),
                    Param(
                        "mean_sun",
                        "Mean over 24 hours of the sun on this direction.",
                        unit="W/m**2",
                        symbol="J_p",
                        hard_min=0.0,
                    ),
                ),
            ),
            Param(
                "inner_walls",
                "Walls, floors and ceilings to rooms without cooling.",
                kind="table",
                min_rows=1,
                max_rows=30,
                required=False,
                fields=(
                    Param(
                        "transmittance",
                        "Heat transfer coefficient (U value).",
                        unit="W/(m**2*K)",
                        symbol="K",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("area", "Area.", unit="m**2", symbol="F", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "neighbour_excess",
                        "Mean temperature of the room next door above the mean outdoors.",
                        unit="delta_degC",
                        symbol="Δt_ls",
                        hard_min=-30.0,
                        hard_max=60.0,
                    ),
                ),
            ),
            Param(
                "surface_coefficient",
                "Heat transfer coefficient outdoors.",
                unit="W/(m**2*K)",
                symbol="α_w",
                hard_min=1.0,
                hard_max=200.0,
                default=19.0,
                default_reason="usual value in summer",
            ),
            Param(
                "daily_mean",
                "Mean temperature outdoors of the design day.",
                unit="degC",
                symbol="t_wp",
                hard_min=-10.0,
                hard_max=55.0,
            ),
            Param(
                "room_temperature",
                "Design temperature of the room in summer.",
                unit="degC",
                symbol="t_n",
                hard_min=0.0,
                hard_max=45.0,
            ),
        ),
        outputs=(
            Output("load", "Cooling load of all parts.", "W", "Q_c"),
            Output("outer_load", "Outer walls.", "W", "Q_o"),
            Output("inner_load", "Inner walls, floors and ceilings.", "W", "Q_i"),
            Output("highest_sol_air", "Highest mean sol-air temperature of an outer wall.", "degC", "t_zp"),
        ),
        formulas=(
            "t_zp = t_wp + ρ_s·J_p/α_w",
            "Q_o = Σ K·F·(t_zp − t_n)",
            "Q_i = Σ K·F·(t_wp + Δt_ls − t_n)",
            "Q_c = Q_o + Q_i",
        ),
        assumptions=("Outer walls with a decrement factor of at most 0.2, and a room that may vary by ±1 °C or more.",),
        limitations=(
            "For light walls, roofs and windows the load changes with the hour: mechanical/N-2101.",
            "Inner walls count when the room next door is more than 3 K warmer.",
        ),
        sources=(GB_50736_LOADS,),
        related=(
            "mechanical/N-2101",
            "mechanical/N-2109",
            "mechanical/H-7006",
        ),
        formula=_formula,
    )
)
