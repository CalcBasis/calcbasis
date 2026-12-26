"""mechanical/N-5117 — trap of a condensate pan."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own

CALC_ID = "mechanical/N-5117"


GRAVITY = 9.80665  # m/s²


def _formula(v, ctx):
    head = abs(v["pressure"]) / (1000.0 * GRAVITY) * 1000.0  # mm
    suction = v["pressure"] < 0.0
    drop = (head if suction else 0.0) + v["reserve"]
    seal = (0.5 * head if suction else head) + v["reserve"]
    if v["reserve"] == 0.0:
        ctx.warn("no_reserve", "The heights have no reserve for evaporation, surges and dirt.")
    return {"pressure_head": head, "outlet_drop": drop, "seal_depth": seal, "total_height": drop + seal}


register(
    Calculation(
        id=CALC_ID,
        name="Condensate trap of an air handling unit",
        version="1.0.0",
        summary=(
            "Least height of the outlet below the drain pan and least depth of the water seal of a condensate "
            "trap, for a pan on the suction side or on the pressure side of the fan."
        ),
        keywords=(
            "condensate trap height",
            "air handler drain trap",
            "water seal depth",
            "condensate drain negative pressure",
            "P-trap air conditioning",
            "冷凝水水封",
            "水封高度",
            "存水弯",
            "冷凝水盘排水",
        ),
        inputs=(
            Param(
                "pressure",
                "Pressure in the unit at the pan against the room: negative before the fan, positive behind it. Take the highest value, with dirty filters.",
                unit="Pa",
                symbol="p_g",
                hard_min=-10000.0,
                hard_max=10000.0,
                soft_min=-3000.0,
                soft_max=3000.0,
                range_reason="usual air handling units",
            ),
            Param(
                "reserve",
                "Reserve added to both heights, for evaporation, surges and dirt.",
                unit="mm",
                symbol="s_r",
                hard_min=0.0,
                default=0.0,
                default_reason="the bare balance; add your own",
            ),
        ),
        outputs=(
            Output("pressure_head", "Column of water that balances the pressure.", "mm", "h_p"),
            Output("outlet_drop", "Least height of the drain of the pan above the overflow of the trap.", "mm", "H_a"),
            Output(
                "seal_depth",
                "Least depth of the seal: from the overflow down to the top of the lower bend.",
                "mm",
                "H_b",
            ),
            Output("total_height", "Sum of both, for the space below the pan.", "mm", "H_t"),
        ),
        formulas=(
            "h_p = |p_g|/(ρ·g), ρ = 1000 kg/m³, g = 9.80665 m/s²",
            "H_a = h_p + s_r (p_g < 0), H_a = s_r (p_g ≥ 0)",
            "H_b = h_p/2 + s_r (p_g < 0), H_b = h_p + s_r (p_g ≥ 0)",
            "H_t = H_a + H_b",
        ),
        assumptions=(
            "Both legs of the trap have the same bore and are open to the unit and to the room.",
            (
                "On the suction side the seal is weakest when the fan starts and no condensate flows: the water rises "
                "by half the head in one leg and falls by half in the other."
            ),
            "On the pressure side the water in the leg towards the unit stands lower by the whole head.",
        ),
        limitations=(
            "A trap that has dried out lets air through: fill it before the season.",
            "Each pan needs a trap of its own when the pressures differ.",
            "Losses of the flowing condensate are not included.",
        ),
        sources=(
            own(
                "Balance of water columns",
                "Hydrostatics of a U-tube between the pressure in the unit and that of the room.",
            ),
        ),
        related=(
            "mechanical/F-9004",
            "mechanical/N-5003",
            "mechanical/D-1009",
        ),
        formula=_formula,
    )
)
