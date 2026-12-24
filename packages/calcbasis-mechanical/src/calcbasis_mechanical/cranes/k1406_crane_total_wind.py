"""mechanical/K-1406 — wind on a whole crane, also from an oblique direction."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import AIR, OLD_ISO, STATICS, iso4302, positive

CALC_ID = "mechanical/K-1406"


def _formula(v, ctx):
    angle = math.radians(v["wind_angle"])
    along, across = math.cos(angle) ** 2, math.sin(angle) ** 2
    first = second = first_turn = second_turn = 0.0
    for r in v["parts"]:
        pressure = AIR * (v["wind_speed"] * r["speed_ratio"]) ** 2 / 1000.0
        a, b = pressure * r["area_1"] * r["coefficient_1"], pressure * r["area_2"] * r["coefficient_2"]
        first, second = first + a, second + b
        first_turn, second_turn = first_turn + a * r["height"], second_turn + b * r["height"]
    force = first * along + second * across
    moment = first_turn * along + second_turn * across
    out = {
        "pressure": AIR * v["wind_speed"] ** 2,
        "force": force,
        "moment": moment,
        "force_1": first,
        "moment_1": first_turn,
        "force_2": second,
        "moment_2": second_turn,
        "component_1": force * math.cos(angle),
        "component_2": force * math.sin(angle),
        "turn_1": moment * math.cos(angle),
        "turn_2": moment * math.sin(angle),
    }
    if force > 0.0:
        out["force_height"] = moment / force
    return out


def _area(name, text, symbol):
    return Param(name, text, unit="m**2", symbol=symbol, hard_min=0.0)


def _shape(name, text, symbol):
    return Param(name, text, symbol=symbol, hard_min=0.0, hard_max=5.0)


register(
    Calculation(
        id=CALC_ID,
        name="Wind on a whole crane from any direction",
        version="1.0.0",
        summary="Total wind force of a crane and its moment at rail level from the areas, force coefficients and heights of its parts, for wind along, across and at an angle, by ISO 4302.",
        keywords=(
            "total wind force crane",
            "crane wind moment sum of parts",
            "oblique wind crane",
            "起重机 整机风力 风弯矩",
            "起重机 斜向风",
            "迎风面积 标高 力系数 汇总",
        ),
        inputs=(
            Param(
                "parts",
                "Parts of the crane, each with its area as seen from two directions.",
                kind="table",
                min_rows=1,
                max_rows=40,
                fields=(
                    _area("area_1", "Area that faces wind along direction 1, such as along the rails.", "A_1i"),
                    _shape("coefficient_1", "Force coefficient for this area, with shielding.", "C_1i"),
                    _area("area_2", "Area that faces wind along direction 2, square to direction 1.", "A_2i"),
                    _shape("coefficient_2", "Force coefficient for this area, with shielding.", "C_2i"),
                    Param("height", "Centre of the part above the rail.", unit="m", symbol="h_i", hard_min=0.0),
                    Param(
                        "speed_ratio",
                        "Wind speed at this height over the common speed. Enter 1 if it is the same.",
                        symbol="k_i",
                        hard_min=0.0,
                        hard_max=5.0,
                    ),
                ),
            ),
            positive("wind_speed", "Common design wind speed.", "m/s", "v", hard_max=100.0),
            Param(
                "wind_angle",
                "Angle between the wind and direction 1.",
                unit="deg",
                symbol="β",
                default=0.0,
                default_reason="wind along direction 1",
                hard_min=0.0,
                hard_max=90.0,
            ),
        ),
        outputs=(
            Output("force", "Wind force in the direction of the wind.", "kN", "F"),
            Output("moment", "Its moment at rail level.", "kN*m", "M"),
            Output("force_height", "Height at which it acts.", "m", "h_w"),
            Output("pressure", "Wind pressure at the common speed.", "Pa", "p"),
            Output("force_1", "Wind force with the wind along direction 1.", "kN", "F_1"),
            Output("moment_1", "Its moment at rail level.", "kN*m", "M_1"),
            Output("force_2", "Wind force with the wind along direction 2.", "kN", "F_2"),
            Output("moment_2", "Its moment at rail level.", "kN*m", "M_2"),
            Output("component_1", "Part of the oblique force along direction 1.", "kN", "F_a"),
            Output("component_2", "Part of the oblique force along direction 2.", "kN", "F_b"),
            Output("turn_1", "Part of the oblique moment that tips along direction 1.", "kN*m", "M_a"),
            Output("turn_2", "Part of the oblique moment that tips along direction 2.", "kN*m", "M_b"),
        ),
        formulas=(
            "p_i = 0.613·(k_i·v)², p = 0.613·v²",
            "F_1 = Σ p_i·A_1i·C_1i, M_1 = Σ p_i·A_1i·C_1i·h_i; F_2 and M_2 in the same way",
            "F = F_1·cos²β + F_2·sin²β, M = M_1·cos²β + M_2·sin²β, h_w = M/F",
            "F_a = F·cos β, F_b = F·sin β, M_a = M·cos β, M_b = M·sin β",
        ),
        assumptions=(
            "Each face gets the force p·A·C·sin²θ in the direction of the wind, where θ is the angle between wind and face.",
            "The two directions are square to each other, and the parts are lined up with them.",
        ),
        limitations=(
            OLD_ISO,
            "The oblique force is never larger than the larger of the two straight ones. Wind on the corner of a square lattice tower is an exception with 1.2 times the force on a face. See the page for towers.",
            "Get the force coefficient and the shielding of each part from the page for crane members.",
            "For storm wind ISO 4302 lets you use one pressure for every 10 m of height, or the pressure at the top for all.",
            "Wind on the hook load is separate. It acts at the head of the rope.",
        ),
        sources=(
            iso4302(
                "clauses 2, 4 and 5.4",
                "Pressure from speed, force of a part, sum over the parts, and the sine rule for an angle.",
            ),
            STATICS,
        ),
        related=("mechanical/K-1401", "mechanical/K-1402", "mechanical/K-1404", "mechanical/K-7101"),
        formula=_formula,
    )
)
