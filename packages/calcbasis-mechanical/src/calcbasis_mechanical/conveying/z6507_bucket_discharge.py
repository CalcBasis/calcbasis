"""mechanical/Z-6507 — centrifugal or gravity discharge at the head of a bucket elevator."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import CENTRIFUGAL, G, one_of

CALC_ID = "mechanical/Z-6507"


def _formula(v, ctx):
    one_of(CALC_ID, v, ("speed", "head_speed"))
    radius, reach = v["head_diameter"] / 2000.0, v["projection"] / 1000.0
    turning = v["speed"] / radius if v["head_speed"] is None else v["head_speed"] * math.pi / 30.0
    pole = G / turning**2
    middle = radius + reach / 2.0
    critical = math.sqrt(G / middle)
    mode = 1 if pole <= radius else 3 if pole > radius + reach else 2
    return {
        "pole_distance": 1000.0 * pole,
        "discharge_mode": mode,
        "shaft_speed": turning * 30.0 / math.pi,
        "belt_speed": turning * radius,
        "critical_speed": critical * 30.0 / math.pi,
        "critical_belt_speed": critical * radius,
        "force_ratio": middle / pole,
        "edge_speed": turning * (radius + reach),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Centrifugal or gravity discharge at the head of a bucket elevator",
        version="1.0.0",
        summary="Pole distance of a bucket elevator head, whether the buckets empty by centrifugal force, by gravity or by both, and the speed at which the load becomes weightless at the top.",
        keywords=(
            "pole distance",
            "centrifugal discharge",
            "gravity discharge",
            "head pulley speed",
            "bucket emptying",
            "极距",
            "离心卸料",
            "重力卸料",
            "混合卸料",
            "头轮转速",
        ),
        inputs=(
            Param(
                "head_diameter",
                "Diameter of the head pulley or pitch diameter of the sprocket, with the belt.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "projection",
                "Distance from there to the outer edge of the bucket.",
                unit="mm",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "speed",
                "Speed of belt or chain. Give this or the speed of the head shaft.",
                unit="m/s",
                symbol="V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "head_speed",
                "Speed of the head shaft.",
                unit="rpm",
                symbol="n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("pole_distance", "Height of the pole above the shaft.", "mm", "l_p"),
            Output("discharge_mode", "1 centrifugal, 2 mixed, 3 gravity.", "1", "k_d"),
            Output("shaft_speed", "Speed of the head shaft.", "rpm", "n_h"),
            Output("belt_speed", "Speed of belt or chain.", "m/s", "V_b"),
            Output(
                "critical_speed",
                "Speed at which the load in the middle of the bucket is weightless at the top.",
                "rpm",
                "n_c",
            ),
            Output("critical_belt_speed", "The same as speed of belt or chain.", "m/s", "V_c"),
            Output("force_ratio", "Centrifugal force over weight in the middle of the bucket.", "1", "r_c"),
            Output("edge_speed", "Speed of the outer edge of the bucket.", "m/s", "V_e"),
        ),
        formulas=(
            "V_b = π·D·n_h/60, l_p = g/ω² = g·D²/(4·V_b²)",
            "k_d = 1 for l_p ≤ D/2, 3 for l_p > D/2 + p, else 2",
            "r_c = (D + p)/(2·l_p), n_c = n_h/√r_c, V_c = V_b/√r_c",
        ),
        assumptions=(
            "The resultant of weight and centrifugal force points away from the pole everywhere on the wheel.",
            "With the pole inside the pulley the load is pressed to the outer wall and thrown off. With the pole beyond the path of the outer edge it is pressed to the inner wall and slides out.",
        ),
        limitations=(
            "This tells how the buckets empty, not where the material lands.",
            "Sticky or very light material empties later than the forces suggest.",
        ),
        sources=(CENTRIFUGAL,),
        related=(
            "mechanical/Z-6501",
            "mechanical/Z-6505",
            "mechanical/Z-4401",
        ),
        formula=_formula,
    )
)
