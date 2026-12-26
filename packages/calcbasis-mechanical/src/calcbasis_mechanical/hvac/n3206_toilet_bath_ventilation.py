"""mechanical/N-3206 — air of toilets, showers and bath rooms."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50736_TOILET

CALC_ID = "mechanical/N-3206"


def _formula(v, ctx):
    rows = v["rooms"]
    volume = sum(r["floor_area"] * r["height"] for r in rows)
    flows = [r["floor_area"] * r["height"] * r["air_changes"] for r in rows]
    exhaust = sum(flows)
    supply = v["supply_share"] * exhaust
    if max(r["air_changes"] for r in rows) > 12.0:
        ctx.warn(
            "many_changes",
            "A room is given more than 12 air changes an hour, which is above everything table 3 of the explanation holds.",
        )
    return {
        "exhaust": exhaust,
        "supply": supply,
        "imbalance": exhaust - supply,
        "fan_flow": v["fan_margin"] * exhaust,
        "shaft_area": exhaust / 3600.0 / v["shaft_velocity"],
        "shaft_side": math.sqrt(exhaust / 3600.0 / v["shaft_velocity"]),
        "volume": volume,
        "mean_changes": exhaust / volume,
        "largest": max(flows),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Ventilation of public toilets, showers and bath rooms, with the shaft that collects them (GB 50736)",
        version="1.0.0",
        summary=(
            "Exhaust air of public toilets, showers, bath rooms and the rooms that belong to them, from the air "
            "changes of the explanation of clause 6.3.6 of GB 50736, with the make-up air that keeps them under "
            "pressure against the changing room, the air the shaft carries and the size of that shaft."
        ),
        keywords=(
            "toilet ventilation",
            "bath room air changes",
            "shower exhaust",
            "exhaust shaft of toilets",
            "negative pressure of a toilet",
            "卫生间通风",
            "浴室换气次数",
            "淋浴间排风",
            "排风竖井",
            "卫生间负压",
        ),
        inputs=(
            Param(
                "rooms",
                "Toilets, showers, bath rooms, changing rooms and corridors on the shaft, each with its size and its air changes. Table 3 of the explanation gives per hour: 5 to 10 for a public toilet, 5 to 6 for showers, 6 to 8 for a pool bath, 6 to 8 for a sauna or a steam bath, 10 for a single bath room or a shower room with fewer than five heads, 2 to 3 for a changing room and 1 to 2 for a corridor or a hall.",
                kind="table",
                min_rows=1,
                max_rows=40,
                fields=(
                    Param(
                        "floor_area",
                        "Floor area of the room.",
                        unit="m**2",
                        symbol="A",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("height", "Height of the room.", unit="m", symbol="H", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "air_changes",
                        "Air changes an hour of the room.",
                        unit="1/h",
                        symbol="n",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            Param(
                "supply_share",
                "Make-up air over the exhaust air. Below 1 the room stays under pressure. The code asks for a negative pressure against the changing room and the other public rooms.",
                unit="1",
                symbol="φ",
                hard_min=0.5,
                hard_max=1.0,
                default=0.9,
                default_reason="a tenth less supply than exhaust, which holds the room under pressure",
            ),
            Param(
                "shaft_velocity",
                "Air velocity in the shaft, for its area. Table 6.6.4-2 gives 1.0 m/s to 1.5 m/s for an exhaust shaft of a natural system; a mechanical shaft carries more.",
                unit="m/s",
                symbol="v",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=15.0,
                default=5.0,
                default_reason="a mechanical exhaust shaft",
            ),
            Param(
                "fan_margin",
                "Margin on the flow when the fan is chosen.",
                unit="1",
                symbol="k",
                hard_min=1.0,
                hard_max=1.5,
                default=1.1,
                default_reason="a tenth over the flow, as a fan is usually chosen",
            ),
        ),
        outputs=(
            Output("exhaust", "Exhaust air of all the rooms.", "m**3/h", "L"),
            Output("supply", "Make-up air that is brought in.", "m**3/h", "L_s"),
            Output(
                "imbalance",
                "Air that comes in through the doors and the leaks, which holds the rooms under pressure.",
                "m**3/h",
                "L_d",
            ),
            Output("fan_flow", "Flow the fan is chosen for.", "m**3/h", "L_f"),
            Output("shaft_area", "Free area of the shaft.", "m**2", "A_s"),
            Output("shaft_side", "Side of a square shaft with that area.", "m", "a"),
            Output("volume", "Volume of all the rooms.", "m**3", "V"),
            Output("mean_changes", "Air changes of all the rooms together.", "1/h", "n_m"),
            Output("largest", "Exhaust of the room that needs the most.", "m**3/h", "L_x"),
        ),
        formulas=(
            "L = Σ A·H·n",
            "L_s = φ·L, L_d = L − L_s",
            "L_f = k·L",
            "A_s = L/(3600 s/h · v)",
        ),
        assumptions=(
            "Every room is exhausted by the same system and the air of all of them goes up the same shaft.",
            (
                "The air changes are the ones of table 3 of the explanation, which are for the room itself and not "
                "for the sauna or steam cabin inside it."
            ),
            (
                "The make-up air comes in through the doors from the rooms around, which is how the negative pressure "
                "is held."
            ),
        ),
        limitations=(
            (
                "The code only asks that the air changes are used; the numbers are in the explanation, not in the "
                "rule itself."
            ),
            (
                "A shower room that holds a sauna or a steam cabin without a room of its own needs more air changes "
                "than the table gives, as the explanation says."
            ),
            "The shaft area is the free area. Add for the lining, the fire dampers and the bends.",
            (
                "The heat and the moisture the room loses with that air are not worked out here. Use "
                "mechanical/N-3001 for them."
            ),
        ),
        sources=(GB_50736_TOILET,),
        related=(
            "mechanical/N-3201",
            "mechanical/N-3202",
            "mechanical/N-6106",
            "mechanical/N-6201",
        ),
        formula=_formula,
    )
)
